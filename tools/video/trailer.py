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
"""trailer - cut the trailer from the finished clips plus text cards.

Why a script: the trailer is re-cut whenever a clip is re-recorded, and
the German version differs only in its text cards (and uses the German
clips). So the cut is data (a list of segments), not a hand edit.

A segment is either
  ('card', duration, title, subtitle)   a black card with the logo
                                        (title card / end card) or a
                                        section title (no logo)
  ('clip', file, start, duration)       a piece of a finished MP4
Every piece is normalised first (1920x1080, 30 fps, yuv420p, AAC 48 kHz
stereo; cards get silence - the owner wants game sound only, no music),
with 0.3 s fades in and out, then joined with ffmpeg's concat demuxer
and encoded once more with the same settings as encode.py.

The cards are drawn with Pillow: the mod logo (assets-source/branding/
logo_master.png of the vanguard repo, --logo) and a DIN-style font
(misc/din1451alt.ttf there, --font), close to the menus' look. The text
says only what the clips show - no invented claims.

Usage:  trailer.py --lang en|de --clips DIR --logo PNG --font TTF OUT.mp4
"""
import argparse
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import encode  # noqa: E402

W, H, FPS = 1920, 1080, 30
FADE = 0.3

# The cut, per language: the same pictures, only the text and the clip
# language differ. Start/duration are seconds into the finished clips.
TEXT = {
    'en': {
        'title': ('VanguardMod', 'a mod for ET: Legacy'),
        'hub': ('THE SERVER HUB', 'join official servers from the main menu'),
        'gungame': ('GUN GAME', 'one kill, next weapon'),
        'tripmine': ('TRIP MINES', 'place, arm with the pliers, wait'),
        'hns': ("HIDE 'N SEEK", 'the hider cam shows how well you hide'),
        'chat': ('THE NEW CHAT', 'all, team and fireteam at a glance'),
        'end': ('vanguardmod.com', 'VanguardMod'),
    },
    'de': {
        'title': ('VanguardMod', 'eine Mod für ET: Legacy'),
        'hub': ('DER SERVER-HUB', 'offizielle Server direkt aus dem Hauptmenü'),
        'gungame': ('GUN GAME', 'ein Kill, nächste Waffe'),
        'tripmine': ('STOLPERDRAHT-MINEN', 'legen, mit der Zange scharf machen, warten'),
        'hns': ('VERSTECKEN', 'die Versteck-Kamera zeigt, wie gut du versteckt bist'),
        'chat': ('DER NEUE CHAT', 'Alle, Team und Fireteam auf einen Blick'),
        'end': ('vanguardmod.com', 'VanguardMod'),
    },
}


def cut(lang):
    """The segment list. Clip files are the published names in videos/."""
    t = TEXT[lang]
    sfx = '' if lang == 'en' else '-de'
    return [
        ('card', 3.5, t['title'][0], t['title'][1], True),
        ('card', 1.8, t['hub'][0], t['hub'][1], False),
        ('clip', 'menus-walkthrough%s.mp4' % sfx, 4.0, 12.0),
        ('card', 1.8, t['gungame'][0], t['gungame'][1], False),
        ('clip', 'fun-modes-gun-game%s.mp4' % sfx, 2.0, 14.0),
        ('card', 1.8, t['tripmine'][0], t['tripmine'][1], False),
        ('clip', 'fun-modes-trip-mine%s.mp4' % sfx, 0.0, 15.0),
        ('card', 1.8, t['hns'][0], t['hns'][1], False),
        ('clip', 'fun-modes-hns-hidecam%s.mp4' % sfx, 2.5, 11.0),
        ('card', 1.8, t['chat'][0], t['chat'][1], False),
        ('clip', 'chat-styles%s.mp4' % sfx, 2.0, 12.0),
        ('card', 4.0, t['end'][0], t['end'][1], True),
    ]


def draw_card(png, title, subtitle, logo, font, with_logo):
    from PIL import Image, ImageDraw, ImageFont
    # black like the logo's own background (no visible square around it)
    img = Image.new('RGB', (W, H), (0, 0, 0))
    d = ImageDraw.Draw(img)
    y = H // 2 - 60
    if with_logo:
        # the logo above the text, ~45 % of the height
        lg = Image.open(logo).convert('RGBA')
        size = int(H * 0.45)
        lg = lg.resize((size, size), Image.LANCZOS)
        img.paste(lg, ((W - size) // 2, int(H * 0.08)), lg)
        y = int(H * 0.58)
    f1 = ImageFont.truetype(font, 96 if with_logo else 110)
    f2 = ImageFont.truetype(font, 44)
    # a thin red rule like the menus' accent colour
    tw = d.textlength(title, font=f1)
    d.text(((W - tw) / 2, y), title, font=f1, fill=(232, 227, 219))
    d.rectangle([(W / 2 - 90, y + 140), (W / 2 + 90, y + 146)], fill=(183, 28, 28))
    sw = d.textlength(subtitle, font=f2)
    d.text(((W - sw) / 2, y + 170), subtitle, font=f2, fill=(170, 164, 156))
    img.save(png)


def run(argv):
    subprocess.run(argv, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('--lang', default='en', choices=sorted(TEXT))
    p.add_argument('--clips', required=True, help='folder with the finished clips (videos/)')
    p.add_argument('--logo', required=True)
    p.add_argument('--font', required=True)
    p.add_argument('out')
    a = p.parse_args(argv)
    ff = encode.ffmpeg_exe()
    tmp = tempfile.mkdtemp(prefix='vgtrailer-')
    parts = []
    norm = ('scale=%d:%d:flags=lanczos,fps=%d,format=yuv420p' % (W, H, FPS))
    for i, seg in enumerate(cut(a.lang)):
        out = os.path.join(tmp, '%02d.mp4' % i)
        if seg[0] == 'card':
            _, dur, title, sub, logo = seg
            png = os.path.join(tmp, '%02d.png' % i)
            draw_card(png, title, sub, a.logo, a.font, logo)
            vf = '%s,fade=in:d=%g,fade=out:st=%g:d=%g' % (norm, FADE, dur - FADE, FADE)
            run([ff, '-y', '-loop', '1', '-t', str(dur), '-i', png,
                 '-f', 'lavfi', '-t', str(dur), '-i', 'anullsrc=r=48000:cl=stereo',
                 '-vf', vf, '-c:v', 'libx264', '-crf', '18', '-c:a', 'aac', '-shortest', out])
        else:
            _, clip, start, dur = seg
            src = os.path.join(a.clips, clip)
            vf = '%s,fade=in:d=%g,fade=out:st=%g:d=%g' % (norm, FADE, dur - FADE, FADE)
            af = 'aresample=48000,aformat=channel_layouts=stereo,afade=in:d=%g,afade=out:st=%g:d=%g' % (
                FADE, dur - FADE, FADE)
            run([ff, '-y', '-ss', str(start), '-t', str(dur), '-i', src, '-vf', vf, '-af', af,
                 '-c:v', 'libx264', '-crf', '18', '-c:a', 'aac', out])
        parts.append(out)
    lst = os.path.join(tmp, 'list.txt')
    with open(lst, 'w') as f:
        for x in parts:
            f.write("file '%s'\n" % x)
    joined = os.path.join(tmp, 'joined.mp4')
    run([ff, '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', joined])
    # final encode: the same settings as every clip (encode.py); no
    # extra fades (every piece has its own)
    base = os.path.splitext(a.out)[0]
    # (encode() prints its JSON result itself; the trailer is ~4x a clip,
    # so the bitrate cap is a bit lower to stay near 15 MB)
    encode.encode([joined], base, poster_at=1.5, fade=False, maxrate='1500k',
                  sheet=base + '-sheet.png')
    for x in os.listdir(tmp):
        os.remove(os.path.join(tmp, x))
    os.rmdir(tmp)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
