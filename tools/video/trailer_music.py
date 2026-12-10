#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 VanguardMod
#
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is
# furnished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in
# all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.
"""trailer_music - the music trailer: a cut that follows the track's beat.

Why a separate script from trailer.py: trailer.py lays clips end to end
with game sound only. Here the music sets the timing - the video lasts
exactly as long as the track, and every cut and card change lands on a
beat (big moments on the drops, calm shots in the intro and breakdown).
Changing the track or a clip means: run `analyse` again, adjust the cut
list in CUT, run `cut`.

Two steps:

  analyse TRACK OUT.json
      Decodes the track (ffmpeg), builds an onset envelope (spectral
      flux), estimates the tempo (autocorrelation of the envelope), lays
      a beat grid (phase = the offset whose beats hit the most onset
      energy), picks the downbeat (the beat of the bar with the most
      bass), measures the energy per bar and splits the track into
      sections where the bar energy jumps. Prints BPM + sections and
      writes everything to OUT.json. Needs numpy + scipy (a tool
      dependency only, e.g. in a venv - not a dependency of any repo).

  cut --beats OUT.json --track TRACK --clips DIR --logo PNG --font TTF
      [--cut trap|hns|zombie|gungame|oitc] [--lang en|de] out.mp4
      Builds the video from a cut list (positions in bars and beats,
      turned into seconds with the beat grid). Each cut list belongs to
      one track: `trap` is the music trailer (Anton Vlasov - Trap Epic,
      CUT_EN), `hns` the Hide 'n Seek gameplay video (Elijah K - The
      Moment of Truth, CUT_HNS), `zombie` the Zombie gameplay video
      (Alex Morgan - Gaming Stream (Arcade Session), CUT_ZOMBIE), `gungame`
      the Gun Game gameplay video (ikoliks_aj - Gaming Music, CUT_GUNGAME),
      `oitc` the One in the Chamber gameplay video (lnplusmusic - Phonk,
      CUT_OITC).
      A cut has its own texts (CUT_TEXT): the
      cards, the captions and the music credit on the end card.

The track itself is never committed to a repository (licence and size:
it stays with the owner); its credit is on the end card.
"""
import argparse
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import encode  # noqa: E402  (ffmpeg_exe, probe_duration, run, encode)

SR = 22050        # analysis sample rate; enough for beats and bass
HOP = 512         # ~23 ms per envelope frame
NFFT = 2048


def decode(track, sr=SR):
    """The track as mono float32 samples (ffmpeg does the mp3 decode)."""
    import numpy as np
    out = subprocess.run([encode.ffmpeg_exe(), '-v', 'error', '-i', track, '-ac', '1',
                          '-ar', str(sr), '-f', 'f32le', '-'], check=True,
                         stdout=subprocess.PIPE).stdout
    return np.frombuffer(out, dtype=np.float32)


def analyse(track):
    import numpy as np
    from scipy.signal import stft, find_peaks
    y = decode(track)
    dur = len(y) / SR
    f, t, Z = stft(y, fs=SR, nperseg=NFFT, noverlap=NFFT - HOP, boundary=None, padded=False)
    mag = np.log1p(100 * np.abs(Z))
    # onset envelope: positive spectral flux, summed over all bins
    flux = np.maximum(np.diff(mag, axis=1), 0).sum(axis=0)
    flux = np.concatenate([[0], flux])
    env = flux - np.convolve(flux, np.ones(16) / 16, mode='same')   # remove the slow trend
    env = np.maximum(env, 0)
    env /= env.max() or 1
    fps = SR / HOP
    times = t   # frame centres in seconds

    # tempo: autocorrelation of the envelope, 70-180 BPM, with a mild
    # preference for ~120 so a half / double tempo does not win by noise
    ac = np.correlate(env, env, mode='full')[len(env) - 1:]
    lags = np.arange(len(ac))
    bpm_of = 60 * fps / np.maximum(lags, 1)
    ok = (bpm_of >= 70) & (bpm_of <= 180)
    weight = np.exp(-0.5 * (np.log2(bpm_of / 120.0) / 0.9) ** 2)
    score = np.where(ok, ac * weight, 0)
    lag = int(np.argmax(score))
    # refine the lag to a fractional value with the neighbours (parabola)
    if 1 <= lag < len(ac) - 1:
        a, b, c = ac[lag - 1], ac[lag], ac[lag + 1]
        lag_f = lag + 0.5 * (a - c) / ((a - 2 * b + c) or 1)
    else:
        lag_f = float(lag)
    period = lag_f / fps
    bpm = 60.0 / period

    # fine tempo + phase: try small tempo changes and every offset, keep
    # the grid whose beats sit on the most onset energy over the track
    def grid_score(per, off):
        bt = np.arange(off, dur, per)
        idx = np.clip(np.round(bt * fps).astype(int), 0, len(env) - 1)
        return env[idx].sum() / len(bt)
    best = (-1, period, 0.0)
    for per in period * (1 + np.linspace(-0.01, 0.01, 41)):
        for off in np.arange(0, per, 1 / fps):
            s = grid_score(per, off)
            if s > best[0]:
                best = (s, per, off)
    _, period, offset = best
    bpm = 60.0 / period
    beats = np.arange(offset, dur, period)

    # downbeat: of the 4 possible bar phases, the one whose beats carry
    # the most bass (kick) energy
    bass = mag[(f >= 30) & (f <= 150)].sum(axis=0)
    bidx = np.clip(np.round(beats * fps).astype(int), 0, len(bass) - 1)
    phase = int(np.argmax([bass[bidx[p::4]].mean() for p in range(4)]))
    downbeats = beats[phase::4]
    # a partial bar before the first downbeat is the pickup
    # energy per bar (RMS) and bass per bar
    rms = np.sqrt(np.convolve(y ** 2, np.ones(HOP) / HOP, mode='same')[::HOP])
    def span_mean(arr, a, b):
        # the last bar can start in the final envelope frame: clamp, so
        # the slice is never empty
        i = min(int(a * fps), len(arr) - 1)
        j = max(min(int(b * fps), len(arr)), i + 1)
        return float(arr[i:j].mean())
    bars = []
    for k, a in enumerate(downbeats):
        b = downbeats[k + 1] if k + 1 < len(downbeats) else dur
        bars.append({'n': k, 'start': round(float(a), 3), 'end': round(float(b), 3),
                     'rms': round(span_mean(rms, a, b), 4),
                     'bass': round(span_mean(bass, a, b), 2),
                     'onset': round(span_mean(env, a, b), 4)})
    # sections: cut where the bar energy (rms, smoothed over 2 bars)
    # jumps by more than 25 % relative, only on 4-bar phrase lines
    e = np.array([b['rms'] for b in bars])
    level = e / (e.max() or 1)
    bounds = [0]
    for k in range(1, len(bars)):
        prev = level[max(0, k - 2):k].mean()
        nxt = level[k:k + 2].mean()
        if abs(nxt - prev) > 0.25 * max(prev, nxt) and k - bounds[-1] >= 4:
            bounds.append(k)
    sections = []
    for i, k in enumerate(bounds):
        j = bounds[i + 1] if i + 1 < len(bounds) else len(bars)
        lv = float(level[k:j].mean())
        sections.append({'from_bar': k, 'to_bar': j, 'start': bars[k]['start'],
                         'end': bars[j - 1]['end'], 'level': round(lv, 3),
                         'kind': 'high' if lv > 0.75 else ('mid' if lv > 0.45 else 'low')})
    # the strongest single hits (for explosions on screen)
    pk, pr = find_peaks(env, height=0.5, distance=int(fps * 0.4))
    hits = sorted(((float(env[i]), float(times[i])) for i in pk), reverse=True)[:40]
    return {
        'track': os.path.basename(track), 'duration': round(dur, 3),
        'bpm': round(bpm, 3), 'beat_period': round(period, 5),
        'first_beat': round(float(offset), 4), 'downbeat_phase': phase,
        'beats': [round(float(b), 4) for b in beats],
        'downbeats': [round(float(b), 4) for b in downbeats],
        'bars': bars, 'sections': sections,
        'hits': [{'t': round(h[1], 3), 'strength': round(h[0], 3)} for h in sorted(hits, key=lambda x: x[1])],
    }


W, H, FPS = 1920, 1080, 30

# ---------------------------------------------------------------------
# The cut. Positions are in BARS of the track (bar 0 = first downbeat;
# 1 bar = 4 beats; at 150 BPM a beat is 0.4 s = exactly 12 frames, so
# every cut lands on a frame boundary). A segment lasts until the next
# one starts; the last one until the track ends. Bars may be fractional
# (b + k/4 = k beats into bar b).
#
#   (bar, 'card',  kind)                    kind: 'title' or 'end'
#   (bar, 'clip',  file, src_start, opts)   a piece of a finished clip
#
# file: a name in --clips / --footage; '{L}' becomes '' (English) or
# '-de' (German) for clips that exist in both languages.
# opts (dict, optional):
#   cap    caption key (TEXT) shown over the piece
#   cappos where: 'top' (default, top left), 'mid' or 'bottom' (left)
#   flash  True: the piece starts with a short white flash (on drops)
#   speed  playback speed (0.5 = half speed), default 1
#   sfx    game-sound level for this piece in the --sfx mix (default 0)
#   de     a different src_start for the German clip (other take)
#
# The sections come from `analyse` (Anton Vlasov "Trap Epic", 150 BPM):
#   bars  0- 3  intro (quiet)              -> title card
#   bars  4-12  drop 1                     -> bot battle, fast cuts
#   bars 13-19  breakdown                  -> server hub and browser
#   bars 20-43  drop 2 (long)              -> trip mine, battle, Gun Game
#   bars 44-47  break (near silence)       -> Hide 'n Seek hider cam
#   bars 48-66  drop 3                     -> battle (third person), chat
#   bars 67-68  dip                        -> calm shot
#   bars 69-74  last drop                  -> fast cuts, round winner
#   bars 75-    outro                      -> end card with the credit
# Big moments sit on downbeats: the trip-mine blast, the Gun Game round
# banner, the chat window popping open, menu changes.
# ---------------------------------------------------------------------

TEXT = {
    'en': {
        'title': ('VanguardMod', 'a mod for ET: Legacy'),
        'end': ('vanguardmod.com', 'VanguardMod'),
        'credit': 'Music: Anton Vlasov – Trap Epic (Pixabay)',
        'hub': ('SERVER HUB', 'official servers and favourites in the main menu'),
        'battle': ('GUN GAME', 'one kill, next weapon'),
        'tripmine': ('TRIP MINES', 'place, arm with the pliers, wait'),
        'hns': ("HIDE 'N SEEK", 'the hider cam shows how well you hide'),
        'chat': ('THE NEW CHAT', 'all, team and fireteam at a glance'),
    },
    'de': {
        'title': ('VanguardMod', 'eine Mod für ET: Legacy'),
        'end': ('vanguardmod.com', 'VanguardMod'),
        'credit': 'Musik: Anton Vlasov – Trap Epic (Pixabay)',
        'hub': ('SERVER-HUB', 'offizielle Server und Favoriten im Hauptmenü'),
        'battle': ('GUN GAME', 'ein Kill, nächste Waffe'),
        'tripmine': ('STOLPERDRAHT-MINEN', 'legen, mit der Zange scharf machen, warten'),
        'hns': ('VERSTECKEN', 'die Versteck-Kamera zeigt, wie gut du versteckt bist'),
        'chat': ('DER NEUE CHAT', 'Alle, Team und Fireteam auf einen Blick'),
    },
}

# The Hide 'n Seek gameplay video (cut `hns`): the cards say what the
# mode is, the captions explain the rules on the shots that show them
# (owner request: a short explanation, then gameplay).
TEXT_HNS = {
    'en': {
        'title': ("HIDE 'N SEEK", 'a VanguardMod game mode for ET: Legacy'),
        'end': ('vanguardmod.com', 'VanguardMod'),
        'credit': 'Music: Elijah K – The Moment of Truth (Pixabay)',
        'hide': ('HIDE!', 'the hiders get a head start - knife only'),
        'blind': ('THE SEEKERS WAIT', 'frozen and blind until the countdown ends'),
        'cam': ('HIDER CAM', 'F5: check your spot from the outside'),
        'meter': ('VISIBILITY METER', 'light, posture, speed: how easy you are to spot'),
        'seek': ('SEEK!', 'the seekers hunt them down'),
        'survive': ('SURVIVE', 'still hidden when the time is up: the hiders win'),
    },
    'de': {
        # the German words are the mod's own (assets/locale/de.po):
        # Hide 'n Seek = VERSTECKEN, hiders = Versteckte, seekers = Sucher
        'title': ('VERSTECKEN', "Hide 'n Seek - ein VanguardMod-Spielmodus für ET: Legacy"),
        'end': ('vanguardmod.com', 'VanguardMod'),
        'credit': 'Musik: Elijah K – The Moment of Truth (Pixabay)',
        'hide': ('VERSTECK DICH!', 'die Versteckten bekommen einen Vorsprung - nur mit Messer'),
        'blind': ('DIE SUCHER WARTEN', 'eingefroren und blind, bis der Countdown endet'),
        'cam': ('VERSTECK-KAMERA', 'F5: das eigene Versteck von außen prüfen'),
        'meter': ('SICHTBARKEIT', 'Licht, Haltung, Tempo: wie leicht man dich entdeckt'),
        'seek': ('SUCHE!', 'die Sucher machen Jagd auf sie'),
        'survive': ('ÜBERLEBT', 'noch versteckt, wenn die Zeit abläuft: die Versteckten gewinnen'),
    },
}

# The Zombie gameplay video (cut `zombie`): the title card names the
# mode, the captions say the rules on the shots that show them (owner
# request 2026-12-08, the same shape as the Hide 'n Seek video). German
# words are the mod's own (assets/locale/de.po, Zombie block): Mensch /
# Menschen, Patient Null, Infektion; the mode name stays "Zombie".
# The credit is the owner's wording (track by Alex Morgan, Pixabay).
TEXT_ZOMBIE = {
    'en': {
        'title': ('ZOMBIE', 'a VanguardMod game mode for ET: Legacy'),
        'end': ('vanguardmod.com', 'VanguardMod'),
        'credit': 'Music: Alex Morgan – Gaming Stream (Arcade Session), Pixabay',
        'prep': ('SPREAD OUT', 'everybody starts as a human - the countdown runs'),
        'zero': ('PATIENT ZERO', 'the infection breaks out: the first zombies rise'),
        'claws': ('ZOMBIES', 'claws only, 250 health, faster, higher jumps'),
        'infect': ('INFECTION', 'a human who goes down rises as a zombie'),
        'shoot': ('HUMANS', 'no respawn: stop them before they reach you'),
        'last': ('LAST HUMAN', 'one left - and everybody knows his name'),
        'zwin': ('NOBODY LEFT', 'every human infected: the zombies win the round'),
        'survive': ('SURVIVE', 'still human when the clock runs out: the humans win'),
    },
    'de': {
        'title': ('ZOMBIE', 'ein VanguardMod-Spielmodus für ET: Legacy'),
        'end': ('vanguardmod.com', 'VanguardMod'),
        'credit': 'Musik: Alex Morgan – Gaming Stream (Arcade Session), Pixabay',
        'prep': ('VERTEILT EUCH', 'alle beginnen als Mensch - der Countdown läuft'),
        'zero': ('PATIENT NULL', 'die Infektion bricht aus: die ersten Zombies erheben sich'),
        'claws': ('ZOMBIES', 'nur Klauen, 250 Leben, schneller, höhere Sprünge'),
        'infect': ('INFEKTION', 'wer als Mensch fällt, kehrt als Zombie zurück'),
        'shoot': ('MENSCHEN', 'kein Respawn: haltet sie auf, bevor sie euch erreichen'),
        'last': ('LETZTER MENSCH', 'nur noch einer - und alle kennen seinen Namen'),
        'zwin': ('KEINER MEHR ÜBRIG', 'alle Menschen infiziert: die Zombies gewinnen die Runde'),
        'survive': ('ÜBERLEBT', 'noch Mensch, wenn die Zeit abläuft: die Menschen gewinnen'),
    },
}

# The Gun Game gameplay video (cut `gungame`): the title card names the
# mode, the captions say the rules on the shots that show them (owner
# request 2026-12-08, the same shape as the Zombie video). German words
# are the mod's own (assets/locale/de.po, Gun Game block): Stufe, LETZTE
# STUFE, Messer, Doppel-Kill; the mode name stays "Gun Game". The credit
# is the owner's wording (track by ikoliks_aj, Pixabay).
TEXT_GUNGAME = {
    'en': {
        'title': ('GUN GAME', 'a VanguardMod game mode for ET: Legacy'),
        'end': ('vanguardmod.com', 'VanguardMod'),
        'credit': 'Music: ikoliks_aj – Gaming Music, Pixabay',
        'go': ('ONE KILL, NEXT WEAPON', 'every kill moves you one step up the ladder'),
        'hud': ('YOUR STEP', 'your weapon, the next one and the leader - always on screen'),
        'ladder': ('THE LADDER', 'SMGs, MG, Panzerfaust, flamethrower ... the server sets it'),
        'multi': ('DOUBLE KILL!', 'multikills and killing sprees are called out'),
        'knife': ('LAST STEP: THE KNIFE', 'everybody sees who is about to win'),
        'win': ('FIRST THROUGH THE LADDER', 'one knife kill on the last step wins the round'),
    },
    'de': {
        'title': ('GUN GAME', 'ein VanguardMod-Spielmodus für ET: Legacy'),
        'end': ('vanguardmod.com', 'VanguardMod'),
        'credit': 'Musik: ikoliks_aj – Gaming Music, Pixabay',
        'go': ('EIN KILL, NÄCHSTE WAFFE', 'jeder Kill bringt dich eine Stufe weiter'),
        'hud': ('DEINE STUFE', 'deine Waffe, die nächste und der Führende - immer im Blick'),
        'ladder': ('DIE LEITER', 'MPs, MG, Panzerfaust, Flammenwerfer ... der Server legt sie fest'),
        'multi': ('DOPPEL-KILL!', 'Multi-Kills und Killing Sprees werden angesagt'),
        'knife': ('LETZTE STUFE: DAS MESSER', 'alle sehen, wer kurz vor dem Sieg steht'),
        'win': ('ALS ERSTER DURCH DIE LEITER', 'ein Messer-Kill auf der letzten Stufe gewinnt die Runde'),
    },
}

# The One in the Chamber gameplay video (cut `oitc`): the title card names
# the mode, the captions say the rules on the shots that show them (owner
# request 2026-12-08, the same shape as the Gun Game video). The mode name
# stays English in German too (owner decision 2026-12-08, de.po); the
# other German words are the mod's own (assets/locale/de.po, One in the
# Chamber block): Kugel, Abschuss, Leben, "im Lauf", Hurry-up. The credit
# follows the other gameplay videos (track by lnplusmusic, Pixabay 278934).
TEXT_OITC = {
    'en': {
        'title': ('ONE IN THE CHAMBER', 'a VanguardMod game mode for ET: Legacy'),
        'end': ('vanguardmod.com', 'VanguardMod'),
        'credit': 'Music: lnplusmusic – Phonk, Pixabay',
        'rules': ('ONE BULLET', 'a knife and a pistol with one bullet - every man for himself'),
        'hit': ('ONE HIT, ONE KILL', 'a pistol hit kills, whatever the health'),
        'refund': ('BULLET BACK', 'every kill puts the bullet back in the chamber'),
        'knife': ('MISSED?', 'chamber empty: now only the knife is left'),
        'lives': ('THREE LIVES', 'lose all three and you watch until the round ends'),
        'hud': ('LIVES, BULLETS, KILLS', 'your state and how many are left - always on screen'),
        'hurry': ('HURRY UP', 'nobody can hide for ever: everybody loses health'),
        'win': ('LAST ONE STANDING', 'the last player with a life left wins the round'),
    },
    'de': {
        'title': ('ONE IN THE CHAMBER', 'ein VanguardMod-Spielmodus für ET: Legacy'),
        'end': ('vanguardmod.com', 'VanguardMod'),
        'credit': 'Musik: lnplusmusic – Phonk, Pixabay',
        'rules': ('EINE KUGEL', 'ein Messer und eine Pistole mit einer Kugel - jeder gegen jeden'),
        'hit': ('EIN TREFFER, EIN ABSCHUSS', 'ein Pistolentreffer tötet, egal wie viel Gesundheit'),
        'refund': ('KUGEL ZURÜCK', 'jeder Abschuss legt die Kugel zurück in den Lauf'),
        'knife': ('DANEBEN?', 'Lauf leer: jetzt bleibt nur das Messer'),
        'lives': ('DREI LEBEN', 'wer alle drei verliert, schaut bis zum Rundenende zu'),
        'hud': ('LEBEN, KUGELN, ABSCHÜSSE', 'dein Stand und wie viele übrig sind - immer im Blick'),
        'hurry': ('HURRY UP', 'niemand kann sich ewig verstecken: alle verlieren Gesundheit'),
        'win': ('WER ZULETZT STEHT', 'der letzte Spieler mit einem Leben gewinnt die Runde'),
    },
}

RED = (183, 28, 28)
LIGHT = (232, 227, 219)
GREY = (170, 164, 156)


def draw_card(png, kind, text, logo, font):
    """Title / end card: black, the logo, the title, a red rule, the
    subtitle; the end card also carries the music credit (small, at the
    bottom - the track's licence needs no credit, the owner wants one)."""
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new('RGB', (W, H), (0, 0, 0))
    d = ImageDraw.Draw(img)
    lg = Image.open(logo).convert('RGBA')
    size = int(H * 0.45)
    lg = lg.resize((size, size), Image.LANCZOS)
    img.paste(lg, ((W - size) // 2, int(H * 0.08)), lg)
    title, sub = text[kind]
    y = int(H * 0.58)
    f1 = ImageFont.truetype(font, 96)
    f2 = ImageFont.truetype(font, 44)
    tw = d.textlength(title, font=f1)
    d.text(((W - tw) / 2, y), title, font=f1, fill=LIGHT)
    d.rectangle([(W / 2 - 90, y + 140), (W / 2 + 90, y + 146)], fill=RED)
    sw = d.textlength(sub, font=f2)
    d.text(((W - sw) / 2, y + 170), sub, font=f2, fill=GREY)
    if kind == 'end':
        f3 = ImageFont.truetype(font, 30)
        cw = d.textlength(text['credit'], font=f3)
        d.text(((W - cw) / 2, H - 70), text['credit'], font=f3, fill=(120, 116, 110))
    img.save(png)


def draw_caption(png, title, sub, font, pos='top'):
    """A caption over the footage, top left: a dark band fading out to the
    right (legible on bright sand and on dark menus alike), the title,
    a red rule, the subtitle - the cards' look, smaller. Top left,
    because the bottom left holds the game's HUD (health, face) and the
    top centre / right the Gun Game line and the compass."""
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    band = Image.new('RGBA', (W, 190), (0, 0, 0, 0))
    bd = ImageDraw.Draw(band)
    for x in range(0, 1100, 4):
        a = int(170 * max(0.0, 1 - x / 1100.0))
        bd.rectangle([(x, 0), (x + 3, 190)], fill=(0, 0, 0, a))
    # 'top' by default; 'mid' / 'bottom' where the clip has its own
    # panel up there (the fireteam box in the chat clip, the menu rail)
    top = {'top': 110, 'mid': 420, 'bottom': H - 330}[pos]
    img.alpha_composite(band, (0, top))
    d = ImageDraw.Draw(img)
    f1 = ImageFont.truetype(font, 72)
    f2 = ImageFont.truetype(font, 36)
    d.text((90, top + 15), title, font=f1, fill=LIGHT + (255,))
    d.rectangle([(92, top + 108), (272, top + 114)], fill=RED + (255,))
    d.text((90, top + 128), sub, font=f2, fill=(205, 200, 192, 255))
    img.save(png)


def bar_time(beats, bar):
    """Seconds of bar <bar> (fractional = beats into the bar)."""
    period = beats['beat_period']
    first = beats['downbeats'][0]
    return first + bar * 4 * period


def find(name, dirs):
    for d in dirs:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    raise SystemExit('trailer_music: %s not found in %s' % (name, ', '.join(dirs)))


def build(cut, lang, beats, track, dirs, logo, font, out, sfx_mix=False, keep=False, text=None):
    import tempfile
    ff = encode.ffmpeg_exe()
    # text: the cut's own texts (CUT_TEXT); the music trailer's by default
    text = text or TEXT[lang]
    sfx_name = '' if lang == 'en' else '-de'
    # pieces next to the output (not /tmp: a 2-minute cut needs ~1 GB)
    tmp = tempfile.mkdtemp(prefix='vgtrmusic-', dir=os.path.dirname(os.path.abspath(out)))
    total_frames = int(round(beats['duration'] * FPS))
    # frame boundaries of all segments, from the beat grid
    starts = [int(round(bar_time(beats, seg[0]) * FPS)) for seg in cut]
    starts[0] = 0
    ends = starts[1:] + [total_frames]
    vparts, aparts = [], []
    norm = 'scale=%d:%d:flags=lanczos,fps=%d,format=yuv420p,setsar=1' % (W, H, FPS)
    for i, seg in enumerate(cut):
        n = ends[i] - starts[i]
        dur = n / float(FPS)
        if n <= 0:
            raise SystemExit('trailer_music: segment %d has no frames' % i)
        vout = os.path.join(tmp, 'v%02d.mp4' % i)
        aout = os.path.join(tmp, 'a%02d.wav' % i)
        gain = 0.0
        if seg[1] == 'card':
            png = os.path.join(tmp, 'c%02d.png' % i)
            draw_card(png, seg[2], text, logo, font)
            # the title card fades in from black over the quiet intro,
            # the end card fades out with the outro
            fade = ('fade=in:st=0:d=1.2' if seg[2] == 'title'
                    else 'fade=in:st=0:d=0.4,fade=out:st=%.3f:d=1.5' % (dur - 1.5))
            encode.run([ff, '-y', '-loop', '1', '-framerate', str(FPS), '-i', png,
                        '-vf', norm + ',' + fade, '-frames:v', str(n),
                        '-c:v', 'libx264', '-crf', '16', '-preset', 'fast', '-an', vout])
            src = None
        else:
            name, start = seg[2], seg[3]
            opts = seg[4] if len(seg) > 4 else {}
            if lang != 'en' and 'de' in opts:
                start = opts['de']
            src = find(name.replace('{L}', sfx_name), dirs)
            speed = opts.get('speed', 1.0)
            need = dur * speed
            have = encode.probe_duration(src) - start
            if have < need - 0.05:
                raise SystemExit('trailer_music: %s has %.2f s from %.2f, segment %d needs %.2f'
                                 % (src, have, start, i, need))
            vf = norm + (',setpts=PTS/%g' % speed if speed != 1.0 else '')
            if opts.get('flash'):
                vf += ',fade=in:st=0:d=0.17:color=white'
            inputs = ['-ss', '%.3f' % start, '-i', src]
            if opts.get('cap'):
                cpng = os.path.join(tmp, 'k%02d.png' % i)
                title, sub = text[opts['cap']]
                draw_caption(cpng, title, sub, font, opts.get('cappos', 'top'))
                inputs += ['-loop', '1', '-framerate', str(FPS), '-i', cpng]
                # the caption slides in with a fade 0.2 s after the cut and
                # fades out 0.3 s before the next one
                fc = ('[0:v]%s[b];[1:v]format=rgba,fade=in:st=0.2:d=0.3:alpha=1,'
                      'fade=out:st=%.3f:d=0.3:alpha=1[c];[b][c]overlay=0:0:shortest=1[v]'
                      % (vf, max(dur - 0.3, 0.5)))
                vargs = ['-filter_complex', fc, '-map', '[v]']
            else:
                vargs = ['-vf', vf]
            encode.run([ff, '-y'] + inputs + vargs + ['-frames:v', str(n), '-c:v', 'libx264',
                                                     '-crf', '16', '-preset', 'fast', '-an', vout])
            gain = opts.get('sfx', 0.0)
        # game sound of this piece (silence for cards and for gain 0)
        if src and gain > 0:
            af = 'aresample=48000,aformat=channel_layouts=stereo,volume=%g,afade=in:d=0.05,afade=out:st=%.3f:d=0.15' % (
                gain, max(dur - 0.15, 0))
            if speed != 1.0:
                af = 'atempo=%g,' % speed + af
            encode.run([ff, '-y', '-ss', '%.3f' % start, '-i', src, '-t', '%.4f' % dur, '-vn', '-af', af,
                        '-c:a', 'pcm_s16le', aout])
        else:
            encode.run([ff, '-y', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-t', '%.4f' % dur,
                        '-c:a', 'pcm_s16le', aout])
        vparts.append(vout)
        aparts.append(aout)
    def concat(parts, outp, extra):
        lst = outp + '.txt'
        with open(lst, 'w') as fh:
            for x in parts:
                fh.write("file '%s'\n" % x)
        encode.run([ff, '-y', '-f', 'concat', '-safe', '0', '-i', lst] + extra + [outp])
    video = os.path.join(tmp, 'video.mp4')
    concat(vparts, video, ['-c', 'copy'])
    game = os.path.join(tmp, 'game.wav')
    concat(aparts, game, ['-c:a', 'pcm_s16le'])
    # the mix: the music at full level; with --sfx the game accents are
    # added under it (their level is set per piece in the cut)
    mixed = os.path.join(tmp, 'mixed.mp4')
    T = total_frames / float(FPS)
    if sfx_mix:
        fc = ('[1:a]aresample=48000,aformat=channel_layouts=stereo[m];[2:a]aformat=channel_layouts=stereo[g];'
              '[m][g]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]')
        encode.run([ff, '-y', '-i', video, '-i', track, '-i', game, '-filter_complex', fc,
                    '-map', '0:v', '-map', '[a]', '-t', '%.4f' % T, '-c:v', 'copy', '-c:a', 'aac',
                    '-b:a', '320k', mixed])
    else:
        encode.run([ff, '-y', '-i', video, '-i', track, '-map', '0:v', '-map', '1:a',
                    '-t', '%.4f' % T, '-c:v', 'copy', '-af', 'aresample=48000', '-c:a', 'aac',
                    '-b:a', '320k', mixed])
    base = os.path.splitext(out)[0]
    # the same final settings as every clip (H.264 + AAC, +faststart);
    # loudnorm off - the track is mastered, and normalising would change
    # its dynamics; a higher bitrate cap: fast cuts need more bits
    encode.encode([mixed], base, poster_at=bar_time(beats, 1.0), fade=False, maxrate='3000k',
                  crf=20, loudnorm=False, sheet=base + '-sheet.png')
    if not keep:
        for x in os.listdir(tmp):
            os.remove(os.path.join(tmp, x))
        os.rmdir(tmp)
    return base + '.mp4'


# The cut itself (see the comment block at the top of the cut section).
# battle.mp4 / battle-clean.mp4: clip_battle.py on oasis, rendered with
# the HUD and with cg_draw2D 0 (same demo, same timeline);
# battle2.mp4: the same on goldrush, without HUD. These three are raw
# footage for the trailer only (not clips in videos/), so they are looked
# up in the --clips folders like the clips.
B, C, G = 'battle.mp4', 'battle-clean.mp4', 'battle2.mp4'
CUT_EN = [
    (0, 'card', 'title'),                                   # intro
    # drop 1: bots fighting, a cut every bar or two
    (4, 'clip', C, 8.0, {'flash': True}),    # oasis: bots storm the gate
    (6, 'clip', G, 22.0),                    # goldrush: following a bot
    (8, 'clip', C, 53.0),                    # Panzerfaust
    (9, 'clip', C, 59.6),                    # rocket through a window
    (10, 'clip', G, 112.0),                  # the tank, close
    (11, 'clip', C, 85.6),                   # fireball (on bar 11)
    # breakdown: the server hub, the browser (favourites), the ESC menu
    (13, 'clip', 'menus-walkthrough{L}.mp4', 1.0, {'cap': 'hub', 'cappos': 'bottom'}),
    (15, 'clip', 'menus-walkthrough{L}.mp4', 6.0, {'de': 7.0}),
    (16.5, 'clip', 'menus-walkthrough{L}.mp4', 11.0, {'de': 16.8}),
    (19, 'clip', 'menus-walkthrough{L}.mp4', 16.2, {'de': 20.2}),
    # drop 2
    (20, 'clip', C, 115.6, {'flash': True}), # flamethrower duel
    (22, 'clip', G, 137.6),                  # flamethrower at the tank
    (24, 'clip', C, 93.5),                   # flamethrower bot, close
    # trip mine: arming, the wire, the blast (11.95 s into the clip) on
    # the downbeat of bar 28 (2 frames early: the clip ends 15.1 s)
    (26, 'clip', 'fun-modes-trip-mine{L}.mp4', 8.70, {'cap': 'tripmine', 'sfx': 0.5}),
    (30, 'clip', G, 60.4),                   # explosion by the tank
    (32, 'clip', C, 137.0),                  # flames through a door
    (33, 'clip', C, 30.0),                   # Panzerfaust in a doorway
    (34, 'clip', G, 52.5),                   # bots running
    # Gun Game: VGTester's race; the round banner (18.2 s) on bar 42
    (36, 'clip', 'fun-modes-gun-game{L}.mp4', 8.6, {'cap': 'battle', 'sfx': 0.4}),
    # break: the hider cam (calm)
    (44, 'clip', 'fun-modes-hns-hidecam{L}.mp4', 8.0, {'cap': 'hns'}),
    # drop 3
    (48, 'clip', B, 119.0, {'flash': True}), # fire, with the Gun Game HUD
    (50, 'clip', B, 54.0),
    (51, 'clip', C, 46.0),                   # (dip bar) calm
    (52, 'clip', G, 58.4),                   # corridor blast
    (53, 'clip', C, 100.5),
    # the chat: the window pops open (6.6 s EN / 7.83 s DE) on bar 56
    (55, 'clip', 'chat-styles{L}.mp4', 5.0, {'cap': 'chat', 'cappos': 'mid', 'de': 6.23}),
    (61, 'clip', C, 24.8),
    (63, 'clip', C, 69.0),
    (65, 'clip', G, 127.0),
    # dip
    (67, 'clip', G, 3.6),                    # night plaza, the burning tank
    # last drop: one cut per bar, then the bots' round winner
    (69, 'clip', C, 88.2, {'flash': True}),
    (70, 'clip', C, 121.0),
    (71, 'clip', C, 89.5),
    (72, 'clip', G, 17.0),
    (73, 'clip', B, 139.4),
    (75, 'card', 'end'),                                    # outro
]


# The Hide 'n Seek gameplay video (owner request 2026-12-07), on
# Elijah K - "The Moment of Truth" (Pixabay 639055, long version,
# 92.69 s, 101.6 BPM, a bar = 2.363 s; `analyse` puts the downbeat of
# bar 0 at 0.59 s). Its shape: intro bars 0-5 (quiet), drop 1 at bar 6
# (the bass comes in), a fading half 12-16, near silence 17-18, drop 2
# at bar 20, fading 27-29, near silence 30-31, drop 3 at bar 32 to the
# end. So: the explanation on the quiet intro, the seekers' release
# exactly on drop 1, the hider cam on the fading half, a near miss in
# the silence that hits on drop 2, the finds on drop 2, the "hiders
# win" banner on drop 3, the credits on the last two bars.
#
# Footage (raw, not clips in videos/; looked up in --clips):
#   hns-oasis.mp4        clip_hnsround.py on oasis (seekers 3, hide 20,
#                        seek 60, infect 1), spectator follow, with HUD
#   hns-adler.mp4        the same on adlernest_hns (seek 45, infect 0)
#   hns-adler-clean.mp4  that demo again with cg_draw2D 0 (no HUD)
#   hns-live2.mp4        clip_hnslive.py on oasis: VGTester hides, hider
#                        cam + meter, a seeker shoots through the window
#                        (first hit 22.6 s), "THE HIDERS WIN" at 59.50 s
#   hns-seeker.mp4       clip_hnslive.py --seeker on adlernest_hns: the
#                        blindfold, released at 17.60 s, the sprint
# Moments are placed so they land on a bar: a clip that starts at
# <moment> - <bars before it> * 2.363 s.
O, A, AC = 'hns-oasis.mp4', 'hns-adler.mp4', 'hns-adler-clean.mp4'
L, SK = 'hns-live2.mp4', 'hns-seeker.mp4'
BAR_HNS = 4 * 60.0 / 101.57      # one bar of the track (s)
CUT_HNS = [
    (0, 'card', 'title'),
    # intro: what the mode is
    (2, 'clip', AC, 6.0, {'cap': 'hide'}),           # hiders run off, knives (from 6 s: no spawn shields)
    # the blindfold counting down; released (17.60 s) on drop 1 (bar 6)
    (4, 'clip', SK, 17.60 - 2 * BAR_HNS, {'cap': 'blind'}),
    # drop 1: the hunt
    (7, 'clip', O, 24.0),                            # a seeker heads out
    (8, 'clip', AC, 82.0, {'cap': 'seek'}),          # sniper right behind two hiders
    (10, 'clip', O, 44.0),                           # shots at a fleeing hider
    (11, 'clip', AC, 96.0),                          # flamethrower
    (12, 'clip', O, 60.0),                           # chase across the square
    # fading half: the hider's tools
    (14, 'clip', L, 0.8, {'cap': 'cam'}),            # F5: the hider cam
    (16, 'clip', L, 0.8 + 2 * BAR_HNS, {'cap': 'meter'}),
    # near silence: SEEK!, a seeker at the window, the hit on drop 2
    (18, 'clip', L, 22.6 - 2 * BAR_HNS),
    # drop 2: finds
    (20, 'clip', O, 136.3, {'flash': True}),
    (21, 'clip', AC, 92.0),
    (22, 'clip', O, 206.8),                          # a seeker finds a hider at a window
    (23, 'clip', A, 36.5),
    (24, 'clip', AC, 108.0),
    (25, 'clip', O, 146.0),
    (26, 'clip', A, 52.30),                          # THE SEEKERS WIN (52.40 s)
    # fading, silence: the last seconds of a round
    (27, 'clip', AC, 24.5),
    (29, 'clip', O, 157.0),
    # "THE HIDERS WIN" (59.50 s) on drop 3 (bar 32)
    (31, 'clip', L, 59.50 - BAR_HNS, {'cap': 'survive'}),
    # the next round already: hiders run, a seeker sprints
    (34, 'clip', AC, 9.0),
    (35, 'clip', O, 6.0),
    (36, 'clip', SK, 20.0),
    (37, 'card', 'end'),
]

# The Zombie gameplay video (owner request 2026-12-08), on Alex Morgan -
# "Gaming Stream (Arcade Session)" (Pixabay, 127.08 s, 130.4 BPM, a bar =
# 1.841 s; `analyse` puts the downbeat of bar 0 at 0.30 s). Its shape
# (bar energy in trailer_music_beats_zombie.json): intro bars 0-3, a
# build 4-8, the beat drops at bar 9, a fill bar every 8 bars (16, 24,
# 32 - bar 32 is near silence), the peak 33-36, a breakdown 37-40, drops
# at 41 and 48 (fill 47), a breakdown 53-56, the last drop 57-66, the
# outro 67-68. So: the title on the intro, the countdown on the build and
# patient zero exactly on the first drop, chases / infections / humans
# shooting on the drops, "THE ZOMBIES WIN" on the peak after the silent
# bar, the "LAST HUMAN" alert on the drop after the breakdown and his
# "THE HUMANS SURVIVE" on bar 48, a new countdown in the second
# breakdown, fast cuts, a last "THE HUMANS SURVIVE" on bar 65, the end
# card with the credit on the last bars.
#
# Footage (raw, not clips in videos/; looked up in --clips; near-lossless
# MKV from render.py --stream, see README): clip_zombieround.py with
# --first 4 --damage 80 --roundtime 75 --rounds 3 on three stock maps,
# rendered with the HUD (the HUD lines are the subject):
#   zombie-oasis.mkv     round 1 the zombies win (banner 62.55 s), round 2
#                        countdown 71-81 s, LAST HUMAN 143.80 s, he survives
#                        (banner 156.55 s), round 3 countdown 165-175 s,
#                        patient zero picked 174.85 s, banner 250.50 s
#   zombie-goldrush.mkv  dusk: flamethrower 47.6 s, a medic downed 60.0 s,
#                        fireball 62.2 s, countdown 83-93 s (round 3 has a
#                        zombie on the tank's mounted MG 212-232 s: not used)
#   zombie-radar.mkv     dark; a knife hit 30.9 s, humans shooting 33.6 s,
#                        a pack of zombies 146.0 s
# Moments are placed on a bar: a segment that starts at <moment> - <bars
# before it> * 1.84094 s.
ZO, ZG, ZR = 'zombie-oasis.mkv', 'zombie-goldrush.mkv', 'zombie-radar.mkv'
BAR_Z = 4 * 60.0 / 130.376     # one bar of the track (s)
CUT_ZOMBIE = [
    (0, 'card', 'title'),                                   # intro
    # the build: a countdown, everybody human
    (3, 'clip', ZO, 71.0, {'cap': 'prep'}),                 # round 2: the humans run out
    (6, 'clip', ZO, 174.85 - 3 * BAR_Z),                    # round 3 counting down ...
    # ... and patient zero picked exactly on the drop (HUD: Humans 10 : 4
    # Zombies), the camera jumps to a patient zero at the zombie spawn
    (9, 'clip', ZO, 174.85, {'cap': 'zero', 'flash': True}),
    (11, 'clip', ZO, 121.0, {'cap': 'claws'}),              # a zombie runs at the humans
    (13, 'clip', ZO, 124.7, {'cap': 'infect'}),             # green zombie on a human, the body
    (15, 'clip', ZO, 132.0),                                # fire in the square
    (16, 'clip', ZO, 128.2),                                # (fill bar) a zombie in the doorway
    # second drop: the humans fight back
    (17, 'clip', ZG, 35.0, {'cap': 'shoot', 'flash': True}),  # a sniper at a zombie in the alley
    (19, 'clip', ZG, 47.6),                                 # a flamethrower on the zombie
    (20, 'clip', ZO, 136.0),                                # a sniper with 1 HP fires
    (21, 'clip', ZG, 200.8),                                # up the stairs, a zombie leaps at a pistol
    (23, 'clip', ZO, 229.0),                                # zombies running
    (24, 'clip', ZO, 27.5),                                 # (fill bar) a zombie into the gunfire
    (25, 'clip', ZG, 60.0, {'flash': True}),                # a medic goes down
    (26, 'clip', ZO, 117.6),                                # a zombie on a human, the humans run
    (27, 'clip', ZO, 192.0),                                # close quarters at a wall
    (28, 'clip', ZG, 28.0),                                 # a zombie medic, close
    (29, 'clip', ZO, 39.0),
    (30, 'clip', ZO, 43.5),                                 # a chase across the square
    # the last two humans, the silent bar, THE ZOMBIES WIN on the peak.
    # The captions of the two round results sit on the shot BEFORE the
    # banner: on the banner itself the caption's subtitle ran through the
    # banner's title (both at the same height, checked on the frames)
    (31, 'clip', ZO, 62.55 - 2 * BAR_Z, {'cap': 'zwin'}),
    (33, 'clip', ZO, 62.55),
    (35, 'clip', ZG, 62.15),                                # fireball (half a bar)
    (35.5, 'clip', ZG, 30.2),
    (36, 'clip', ZO, 22.0),                                 # a knife through a door
    # breakdown: fewer and fewer humans
    (37, 'clip', ZG, 55.0),                                 # gunfire down a dusk alley
    (39, 'clip', ZO, 143.80 - 2 * BAR_Z - 0.13),
    # the LAST HUMAN alert on the drop (0.13 s in), then one take to his
    # THE HUMANS SURVIVE on bar 48 (the pieces join without a gap)
    (41, 'clip', ZO, 143.67, {'cap': 'last', 'flash': True}),
    (43, 'clip', ZO, 143.67 + 2 * BAR_Z),
    (45, 'clip', ZO, 156.55 - 3 * BAR_Z, {'cap': 'survive'}),  # the horde behind him
    (48, 'clip', ZO, 156.55),
    (50, 'clip', ZR, 96.0),                                 # radar: a zombie on the run
    (51, 'clip', ZR, 30.8),                                 # a knife hit in the bunker
    (52, 'clip', ZR, 146.0),                                # a pack of zombies
    # breakdown: the next countdown
    (53, 'clip', ZG, 85.0),                                 # goldrush at dusk, humans run
    (55, 'clip', ZO, 165.2),
    # the last drop: one cut per bar
    (57, 'clip', ZO, 96.3, {'flash': True}),                # a zombie leaps at a Thompson
    (58, 'clip', ZG, 24.5),
    (59, 'clip', ZO, 220.9),                                # a zombie medic on the wall
    (60, 'clip', ZR, 33.6),                                 # gunfire in the bunker
    (61, 'clip', ZO, 112.0),                                # humans across the square
    (62, 'clip', ZO, 137.85),
    (63, 'clip', ZO, 231.0),
    # a pistol against the zombies, THE HUMANS SURVIVE (250.50 s) on bar 65
    (64, 'clip', ZO, 250.50 - BAR_Z),
    (66, 'card', 'end'),                                    # credits
]

# The Gun Game gameplay video (owner request 2026-12-08), on ikoliks_aj -
# "Gaming Music" (Pixabay, 140.43 s, 100.0 BPM, a bar = 2.400 s;
# `analyse` puts the downbeat of bar 0 at 1.18 s). Its shape (bar energy
# in trailer_music_beats_gungame.json): intro bars 0-3, a build 4-7, the
# first drop 8-23 (dips on the fill bars 15 and 19), a breakdown 24-35,
# a build 36-39, the second drop 40-54 (fills 47 and 51), the outro
# 55-58. So: the title on the intro, the countdown on the build, "go!"
# and the climb up the ladder step by step on the first drop (a step-up
# on a downbeat where the footage allows), the middle of the ladder on
# the breakdown, the LAST STEP exactly on the second drop, the knife hunt,
# the first round banner on bar 48 (after the fill), the second on bar
# 52, the end card with the credit on the outro.
#
# Footage (raw, not clips in videos/; looked up in --clips; near-lossless
# MKV from render.py --stream): clip_gungameround.py with the default
# 10-step ladder (thompson mp40 sten fg42 mg panzer flamer riflenade
# akimbo knife), 12 bots (16 on goldrush), rendered with the HUD (the Gun Game line
# "Step n/10 <weapon> next: ... Leader: ..." is the subject):
#   gg-oasis.mkv     go! 8.2 s; the camera on the leader [BOT]Hitnrun
#                    from 74 s: FG42 -> Browning (kill 83.5 s) -> Bazooka
#                    (88.8 s, killing spree) -> flamethrower (94 s, but
#                    with the knife in his hands: not used) -> akimbo
#                    (110 s) -> knife, LAST STEP (140.3 s); the
#                    recipe's knife assist teleports him at 181.45 s
#                    (a jump in his view: cut after it), his knife kill
#                    and "[BOT]Hitnrun WINS THE ROUND" at 183.8 s
#   gg-goldrush.mkv  dusk; countdown in a library 5-9 s, rifle grenade
#                    step 199 s, a double kill with explosions 219.5-224 s,
#                    flamethrower (step 7) 159.4-163 s,
#                    [BOT]Lawrence: akimbo 226-243 s, knife (LAST STEP)
#                    243.2 s, teleport at ~271.2 s, banner ~272 s
#   gg-fueldump.mkv  snow; the first 160 s of a take only (the bots spread
#                    out on the big map and the race was slow: the render
#                    was stopped there); FG42 shots at 74 and 96 s
# Stints on other bots (oasis 91-93, 102-108, 128-132 s) and a teamkill
# line (goldrush 175-181 s) are not used.
GO, GG, GF = 'gg-oasis.mkv', 'gg-goldrush.mkv', 'gg-fueldump.mkv'
BAR_GG = 4 * 60.0 / 100.0      # one bar of the track (s)
# Captions sit in the middle ('mid'): at the top (default) the longer
# titles ran into the Gun Game HUD line "Step n/10 ..." at the top centre
# - the subject of the video (seen on the full-size check frames).
CUT_GUNGAME = [
    (0, 'card', 'title'),                                   # intro
    # the build: the countdown, then "GUN GAME: go!"
    (4, 'clip', GG, 5.0, {'cap': 'go', 'cappos': 'mid'}),                    # goldrush: countdown, go!
    (6, 'clip', GO, 9.0),                                   # oasis: bots storm out of the arch
    (7, 'clip', GO, 16.5),                                  # step 1, Thompsons
    # first drop: one step after the other
    (8, 'clip', GO, 24.9, {'flash': True}),                 # a kill: step 2, MP40
    (9, 'clip', GO, 28.6),
    (10, 'clip', GO, 36.0, {'cap': 'hud', 'cappos': 'mid'}),                 # step 3 Sten, the HUD line
    # the leader: FG42 scoped, then (after his kill at 83.5 s) the
    # Browning; 83.5-86 s is his scope view, almost black: left out
    (12, 'clip', GO, 78.7),
    (14, 'clip', GO, 86.0, {'cap': 'ladder', 'cappos': 'mid'}),
    (16, 'clip', GO, 88.6, {'flash': True}),                # Bazooka, killing spree
    # flamethrower: goldrush 159.4 s, not oasis - on the flamethrower
    # step Omni-bots often hold the knife instead (oasis 94-100 s, goldrush
    # 158.5 s and 163-170 s; the HUD says "Flamethrower"), confusing on video
    (17, 'clip', GG, 159.4),
    (19, 'clip', GG, 199.0),                                # (fill bar) rifle grenade
    (20, 'clip', GG, 219.5, {'cap': 'multi', 'cappos': 'mid', 'flash': True}),  # double kill, explosions
    (22, 'clip', GO, 110.0),                                # akimbo Colts, a kill
    # breakdown: the middle of the ladder, calmer shots
    (24, 'clip', GG, 236.0),                                # akimbo Lugers in a hall
    (26, 'clip', GF, 96.0),                                 # fueldump: FG42 in the snow
    (28, 'clip', GG, 127.0),                                # FG42 at dusk
    (30, 'clip', GG, 133.0),                                # Panzerfaust
    (32, 'clip', GO, 120.0),                                # akimbo Colts
    (34, 'clip', GF, 74.0),                                 # fueldump: the FG42 leader
    # build: the last weapons before the knife ...
    (36, 'clip', GO, 134.0),
    (38, 'clip', GG, 243.2 - 2 * BAR_GG),
    # ... and the LAST STEP exactly on the second drop
    (40, 'clip', GG, 243.2, {'cap': 'knife', 'cappos': 'mid', 'flash': True}),
    (42, 'clip', GO, 160.0),                                # the knife hunt
    (44, 'clip', GO, 166.0),                                # a double kill nearby
    (45, 'clip', GO, 170.0),                                # fire, the knife
    (46, 'clip', GG, 250.0),
    # after the assist's jump (181.45 s): the knife kill, the banner on bar 48
    (47.25, 'clip', GO, 183.8 - 0.75 * BAR_GG, {'cap': 'win', 'cappos': 'mid'}),
    (48, 'clip', GO, 183.8),
    (50, 'clip', GG, 260.0),
    (51, 'clip', GG, 267.6),
    (52, 'clip', GG, 271.6, {'flash': True}),               # the second banner
    (55, 'card', 'end'),                                    # credits
]

# One in the Chamber gameplay video (--cut oitc): lnplusmusic - Phonk
# (Pixabay 278934), 113.33 BPM, one bar = 2.118 s (trailer_music_beats_oitc.json).
# The track: a quiet intro (bars 0-5), drop 1 on bar 6 (13.0 s), a fill
# on bar 16, a breakdown bars 27-31 (57.5-68.1 s), drop 2 on bar 32
# (68.1 s), a fill on bar 43, near silence from bar 54 (114.7 s) to the
# end (121.4 s). So: the title card over the intro, the countdown with
# the rules on bars 3-6, the first kills on drop 1, the hurry-up (red
# vignette, everybody loses health) in the breakdown, the streaks and the
# showdown on drop 2, the last man standing and the round banners on bars
# 50-53, the end card with the credit on the outro.
#
# Footage (raw, not clips in videos/; looked up in --clips): two takes of
# clip_oitcround.py (lives 3, one bullet, pistol + knife, 20 bots on
# oasis, 24 on goldrush, the camera on the closest bot with a loaded
# pistol, on a killer for 6 s after his kill), recorded as demos and
# rendered in 1080p only in the windows used here (render.py --seek
# --length --stream, EN and with --lang de; the DE files end in -de).
# A full 1080p render of a 5-minute demo took ~90 min per language on
# the shared box; the windows were picked on 960x540 review renders of
# the whole demos. The times below are demo times (seconds from the
# first snapshot, as `seek` counts them); _ow() turns them into times in
# the window file. Moments (demo times):
#   oasis (bright, busy; round 2 from demo 0, round 3 from ~171 s):
#     0-3 s "ROUND CANCELLED" (the recipe's !mode restart): not used;
#     3.5-10 s countdown with the rule line; 32-35 s [BOT]Bullseye: knife,
#     then a pistol kill; 50-52 s [BOT]Flint: a pistol kill, then the
#     knife; 42-46 s and 61-69 s melee, 69 s Bullseye's 7th kill; 86-106 s
#     hurry-up; 220-232 s a crowd at a door, [BOT]Walter's kills;
#     247-261 s [BOT]Nandet and [BOT]Halfwit kill in turn, hurry-up from
#     252 s; 296-321 s the last ones, "... is out of lives"; 322.1 s
#     "[BOT]Ivor WINS THE ROUND" (the last man standing)
#   goldrush (dusk): 43.8-45 s a pistol kill up close; 87-97 s hurry-up; 261-269 s
#     [BOT]Morgriff's kill; 327.07 s "[BOT]Aimless WINS THE ROUND"
# Not used: the camera switches (a frame with the wrong weapon model or
# an empty view, e.g. oasis 69.6-69.9 s), 261.3-261.8 s on oasis (the
# view in the sand), radar (a third take: too dark at the scale of a
# video).
OITC_WIN = {                   # window -> its first demo second (render.py --seek)
    'oasis-a': 3.5, 'oasis-b': 30.0, 'oasis-c': 86.0, 'oasis-e': 220.0, 'oasis-f': 295.0,
    'goldrush-a': 40.0, 'goldrush-b': 86.0, 'goldrush-c': 260.0, 'goldrush-d': 324.0,
}


# The DE windows (render.py --lang de, same demo, same --seek) do not all
# start on the same frame as the EN ones: the engine's `seek` lands on a
# snapshot, and on some windows it landed up to a second later in the DE run.
# Measured by frame comparison of each DE window against its EN window
# (seconds the DE file is ahead; 0 for the windows not listed). Without it
# the DE video showed the view in the sand at the end of the "lives" piece
# and the oasis banner a second early.
OITC_DE_SHIFT = {'oasis-e': 0.57, 'oasis-f': 0.97, 'goldrush-a': 0.23,
                 'goldrush-b': 0.07, 'goldrush-d': -0.03}


def _ow(bar, win, t, opts=None):
    """A cut segment from window <win> at demo time <t> ({L} picks the -de
    file; its start is moved by OITC_DE_SHIFT, see above)."""
    start = round(t - OITC_WIN[win], 3)
    opts = dict(opts or {})
    if OITC_DE_SHIFT.get(win):
        opts['de'] = round(start - OITC_DE_SHIFT[win], 3)
    seg = (bar, 'clip', 'oitc-%s{L}.mkv' % win, start)
    return seg + (opts,) if opts else seg


BAR_OITC = 4 * 60.0 / 113.333  # one bar of the track (s)
# Captions sit in the middle ('mid'), as in the Gun Game video: at the
# top they would cover the One in the Chamber HUD lines at the top centre
# ("round N  X of Y left  m:ss", "Lives n  Bullets n  Kills n") - the
# subject of the video.
# The round banners appear at these demo times (frame by frame in the
# 1080p windows). All times here are demo times: the 960x540 review
# renders ran up to 3.7 s long by the end of a demo (their frame count
# grew a little at each round change), so every time picked there was
# matched to the 1080p window (frame comparison) before it went in here.
OITC_BANNER = 322.1            # oasis: "[BOT]Ivor WINS THE ROUND"
OITC_BANNER2 = 327.07          # goldrush: "[BOT]Aimless WINS THE ROUND"
CUT_OITC = [
    (0, 'card', 'title'),                                   # intro
    # the build: the countdown with the rule line
    _ow(3, 'oasis-a', 3.5, {'cap': 'rules', 'cappos': 'mid'}),
    _ow(5.5, 'oasis-b', 30.0),                              # up the stairs
    # drop 1: one hit, one kill - the bullet comes back - the knife
    _ow(6, 'oasis-b', 31.9, {'cap': 'hit', 'cappos': 'mid', 'flash': True}),  # Bullseye
    _ow(8, 'oasis-b', 36.2, {'cap': 'refund', 'cappos': 'mid'}),
    _ow(10, 'oasis-b', 50.0, {'flash': True}),              # Flint's pistol kill
    _ow(11, 'oasis-b', 52.1, {'cap': 'knife', 'cappos': 'mid'}),  # Flint, chamber empty
    _ow(13, 'oasis-b', 56.3),
    _ow(15, 'goldrush-a', 43.75),                           # dusk: a pistol kill up close
    _ow(16, 'oasis-b', 42.0),                               # (fill bar) knife melee
    _ow(17, 'oasis-b', 67.0, {'cap': 'hud', 'cappos': 'mid', 'flash': True}),  # Kills 7
    _ow(19, 'oasis-e', 220.6),                              # the crowd at the door
    _ow(21, 'oasis-e', 223.5),
    _ow(23, 'oasis-e', 227.8, {'flash': True}),             # Walter's kills
    _ow(25, 'oasis-c', 95.4),                               # bodies, a kill
    # breakdown: hurry-up, the red vignette
    _ow(27, 'oasis-c', 86.0, {'cap': 'hurry', 'cappos': 'mid'}),
    _ow(30, 'goldrush-b', 87.1),
    # drop 2: the streaks, the lives run out
    _ow(32, 'oasis-e', 247.3, {'flash': True}),             # Nandet, then Halfwit
    _ow(34, 'oasis-e', 253.3),
    _ow(36, 'oasis-e', 257.1, {'cap': 'lives', 'cappos': 'mid'}),
    _ow(38, 'goldrush-c', 261.1, {'flash': True}),          # Morgriff
    _ow(40, 'oasis-f', 296.4),                              # "... is out of lives"
    _ow(42, 'oasis-b', 44.1),                               # melee
    _ow(43, 'oasis-e', 232.0, {'flash': True}),             # (fill bar) Walter again
    _ow(44, 'goldrush-c', 265.4),
    _ow(46, 'oasis-f', 310.6),                              # the last ones walk
    _ow(48, 'oasis-f', 314.8, {'cap': 'win', 'cappos': 'mid'}),
    # the last man standing: his banner 0.75 bar after bar 50 ...
    _ow(50, 'oasis-f', OITC_BANNER - 0.75 * BAR_OITC, {'flash': True}),
    # ... and the goldrush banner, likewise 0.75 bar after bar 52
    _ow(52, 'goldrush-d', OITC_BANNER2 - 0.75 * BAR_OITC, {'flash': True}),
    (54, 'card', 'end'),                                    # credits
]

CUTS = {'trap': CUT_EN, 'hns': CUT_HNS, 'zombie': CUT_ZOMBIE, 'gungame': CUT_GUNGAME, 'oitc': CUT_OITC}
CUT_TEXT = {'trap': TEXT, 'hns': TEXT_HNS, 'zombie': TEXT_ZOMBIE, 'gungame': TEXT_GUNGAME, 'oitc': TEXT_OITC}
# the track length each cut was made for (cmd_cut checks --beats)
CUT_TRACK_LEN = {'trap': 124.83, 'hns': 92.69, 'zombie': 127.08, 'gungame': 140.43, 'oitc': 121.44}


def cmd_cut(a):
    with open(a.beats) as fh:
        beats = json.load(fh)
    dirs = a.clips
    # every cut list is laid on its own track's beat grid: a wrong
    # --beats file would put every cut off the beat without an error, so
    # the track length is checked against the one the cut was made for
    want = CUT_TRACK_LEN.get(a.cut)
    if want and abs(beats['duration'] - want) > 0.5:
        raise SystemExit('trailer_music: cut %s was made for a %.2f s track, --beats is %.2f s'
                         % (a.cut, want, beats['duration']))
    build(CUTS[a.cut], a.lang, beats, a.track, dirs, a.logo, a.font, a.out, a.sfx, a.keep,
          text=CUT_TEXT[a.cut][a.lang])
    return 0


def cmd_analyse(a):
    res = analyse(a.track)
    with open(a.out, 'w') as fh:
        json.dump(res, fh, indent=1)
    print('BPM %.2f  beat %.3f s  first beat %.3f s  downbeat phase %d  bars %d  duration %.2f s'
          % (res['bpm'], res['beat_period'], res['first_beat'], res['downbeat_phase'],
             len(res['bars']), res['duration']))
    for s in res['sections']:
        print('  bars %3d-%3d  %6.2f-%6.2f s  level %.2f  %s'
              % (s['from_bar'], s['to_bar'] - 1, s['start'], s['end'], s['level'], s['kind']))
    return 0


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    sub = p.add_subparsers(dest='cmd', required=True)
    pa = sub.add_parser('analyse', help='beat grid + sections of a track -> json')
    pa.add_argument('track')
    pa.add_argument('out')
    pc = sub.add_parser('cut', help='build a video from a cut list (--cut)')
    pc.add_argument('--beats', required=True, help='json from analyse')
    pc.add_argument('--track', required=True)
    pc.add_argument('--clips', action='append', required=True,
                    help='folder with clips / footage (repeatable, searched in order)')
    pc.add_argument('--logo', required=True)
    pc.add_argument('--font', required=True)
    pc.add_argument('--cut', default='trap', choices=sorted(CUTS),
                    help='which cut list (each belongs to one track, see the docstring)')
    pc.add_argument('--lang', default='en', choices=sorted(TEXT))
    pc.add_argument('--sfx', action='store_true', help='mix short game-sound accents under the music')
    pc.add_argument('--keep', action='store_true', help='keep the temp pieces')
    pc.add_argument('out')
    a = p.parse_args(argv)
    return {'analyse': cmd_analyse, 'cut': cmd_cut}[a.cmd](a)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
