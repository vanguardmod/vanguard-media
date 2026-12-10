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
"""clip_oitcround - bot-only One in the Chamber rounds recorded as a DEMO.

Footage for the One in the Chamber gameplay video (trailer_music.py, cut
"oitc"): whole rounds of the built-in mode `vg_mode oitc` (mod v0.22.0)
seen over the shoulder of the bot who is closest to a fight - the
countdown with the rule line ("One bullet: a pistol hit kills - a kill
gives the bullet back"), one-shot pistol kills, the knife when the
chamber is empty, the HUD line "Lives 2  Bullets 1  Kills 3" of the
followed bot (yellow "Bullets 0" after his shot, back to 1 after a
kill), "n of 12 left" counting down, the hurry-up and the round banner
"<NAME> WINS THE ROUND".

Why a demo (like clip_gungameround.py): render.py replays it frame-exact
at 1920x1080 / 30 fps, and because cgame translates its texts at
playback time the SAME demo renders in English and German (`render.py
--lang de`): the German video shows the German HUD of the mode. What
One in the Chamber draws for a spectator comes from CS_VG_FUN ("vgm" +
"vgo", cg_vg_oitc.c) and from the followed player's snapshot (his
bullets). Not in a spectator demo: the killer's own message feed line
"Bullet back! N in the chamber" (sent to him only) - the captions say it.

The players are Omni-bots only; VGTester is a spectator. Whom he
follows comes from `vg_funtest show all` (devmap cheats: who is alive,
where, which team) and the VG_OITC lines in games.log:

- countdown: a new bot every --follow seconds;
- round: the living bot closest to a living bot of the OTHER team (bots
  never shoot team mates, see docs/GAME_MODES.md, so a fight needs an
  enemy nearby); a bot with the pistol in his hands counts as closer
  (--loaded: Omni-bots fire a loaded pistol at the first enemy they see,
  with the knife out they mostly walk), with hysteresis: a new one only
  when he is clearly closer (--margin units) and the camera held for
  --hold seconds - the picture does not flicker between two bots; when
  the followed bot dies the camera moves on at once (his respawn is not
  interesting);
- a fresh kill: the killer for --streak seconds (his bullet is back, he
  is in a fight - Omni-bots often chain two or three kills: the first
  oasis / goldrush takes had 3 kills in 1 s and 5 kills in 11 s by one
  bot, which the distance rule alone mostly missed);
- after "round=N end": nobody new, the banner stays for _endtime s.

Usage:  clip_oitcround.py [--map oasis] [--name vg-oitc-oasis]
                          [--bots 12] [--rounds 2] [--no-setup]
        then: render.py <name> --stream --set cg_drawSpectatorNames 0

Omni-bots in this mode fight slowly on a big map (oasis, 12 bots: 5
kills in the first 75 s, the rest of the round the hurry-up), so the
takes use more bots (--bots 20) for more fights per minute.
"""
import argparse
import math
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import etrig  # noqa: E402


def settings(a):
    # every One in the Chamber cvar the take relies on is set
    # explicitly: the mode's cvars are archived in the server homepath,
    # an old take's value would otherwise leak in; the rules are the
    # mode's defaults (3 lives, 1 bullet, 1 back per kill, stock knife,
    # every pistol hit kills, each team's own pistol); only the clocks
    # are shorter, so a take is not mostly two bots hiding from each
    # other; the other modes / fun features stay off
    return ['+set', 'vg_fun', '1', '+set', 'vg_mode', 'oitc',
            '+set', 'vg_fun_hns', '0',
            '+set', 'vg_fun_tripmines', '0',
            '+set', 'vg_mode_oitc_lives', '3',
            '+set', 'vg_mode_oitc_bullets', '1',
            '+set', 'vg_mode_oitc_refund', '1',
            '+set', 'vg_mode_oitc_knife', '1',
            '+set', 'vg_mode_oitc_headshot', '0',
            '+set', 'vg_mode_oitc_weapon', 'pistol',
            '+set', 'vg_mode_oitc_respawn', '2',
            '+set', 'vg_mode_oitc_roundtime', str(a.roundtime),
            '+set', 'vg_mode_oitc_hurryup', str(a.hurryup),
            '+set', 'vg_mode_oitc_hurrydamage', '3',
            '+set', 'vg_mode_oitc_hurrytick', '1',
            # rounds 0 + maptime 0: the map never ends while the take
            # runs; the recipe stops after --rounds itself
            '+set', 'vg_mode_oitc_rounds', '0',
            '+set', 'vg_mode_oitc_maptime', '0',
            '+set', 'vg_mode_oitc_preptime', str(a.prep),
            # a longer banner than the default 6 s: the video cuts it on
            # a downbeat and needs some footage before and after
            '+set', 'vg_mode_oitc_endtime', '8',
            '+set', 'vg_mode_oitc_minplayers', '2',
            '+set', 'g_teamForceBalance', '0',
            # more slots than etrig's 16 for a crowded take (bots +
            # VGTester); more bots on the map = more fights per minute
            '+set', 'sv_maxclients', str(max(16, a.bots + 2))]


def sets(a):
    """The settings as ONE '+exec' of a cfg in the server homepath (the
    engine keeps at most 32 '+' commands from the command line, see
    clip_zombieround.py)."""
    w = settings(a)
    lines = ['set %s "%s"' % (w[i + 1], w[i + 2]) for i in range(0, len(w), 3)]
    d = os.path.join(etrig.cfg('SRVHOME'), 'vanguard')
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'vgoitc.cfg'), 'w').write('\n'.join(lines) + '\n')
    return ['+exec', 'vgoitc.cfg']


def setup(a):
    # a killed earlier take can leave "BalanceTeams = 0" in the rig's
    # omni-bot.cfg (the mode turns Omni-bot's balancing off while it runs
    # and restores it only on a clean stop): reset it
    ucfg = os.path.join(etrig.cfg('OMNIBOT'), 'et', 'user', 'omni-bot.cfg')
    if os.path.exists(ucfg):
        txt = open(ucfg).read()
        open(ucfg, 'w').write(re.sub(r'(BalanceTeams\s*=\s*)\d+', r'\g<1>1', txt))
    at = etrig.log_size(etrig.games_log())
    etrig.server_up(a.map, sets(a))
    time.sleep(3)
    etrig.rcon('bot maxbots -1')
    etrig.rcon('bot kickall')
    time.sleep(1)
    # bot addbot <team 1=Axis 2=Allies> <class 0..4>: the class only
    # decides the model (the mode hands out knife + pistol to everybody)
    classes = (0, 1, 2, 3, 4, 0, 1, 2)
    for k in range(a.bots):
        etrig.rcon('bot addbot %d %d' % (1 + k % 2, classes[(k // 2) % len(classes)]))
        time.sleep(0.3)
    etrig.client_up('en')
    time.sleep(8)
    etrig.cmd('team s')
    # wait for the first round's START (see clip_gungameround.py: a
    # "!mode restart" during the very first countdown was ignored)
    if not etrig.wait_log(etrig.games_log(), r'VG_OITC: round=\d+ start', 120, at):
        print('One in the Chamber did not begin (see games.log)')
    time.sleep(2)


# weapon_t of the pistols (bg_public.h): Luger, Colt and their silenced
# twins - what a bot with a bullet holds (with the chamber empty the mode
# leaves him the knife, 1 / 48)
PISTOLS = (2, 7, 14, 39)


def _dist(p, q):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(p, q)))


def record(a):
    gl = etrig.games_log()
    at = etrig.log_size(gl)
    etrig.cmd('record %s' % a.name)
    time.sleep(0.5)
    # a fresh round, so the demo starts with the countdown and its rule line
    etrig.rcon('!mode restart')
    target = -1
    last = 0.0
    rounds_done = 0
    ended_at = None
    kills_seen = 0
    streak = (-1, 0.0)                      # (killer, until)
    t0 = time.time()
    while time.time() - t0 < a.max:
        time.sleep(0.5)
        with open(gl, errors='replace') as f:
            f.seek(at)
            text = f.read()
        starts = len(re.findall(r'VG_OITC: round=\d+ start', text))
        # rounds that really ended: the "!mode restart" at the start of
        # the take aborts the running round ("end winner=none
        # reason=abort"), which must not count
        done = len(re.findall(r'VG_OITC: round=\d+ end winner=(?!none)', text))
        if done > rounds_done:
            rounds_done = done
            ended_at = time.time()
        if rounds_done >= a.rounds and time.time() - ended_at > 9.0:
            break
        if ended_at and time.time() - ended_at < 8.5:
            continue                        # the banner: keep the camera
        sl = etrig.slots()
        live = {n: s for n, s in sl.items() if s['team'] in (1, 2) and s['health'] > 0 and not s['limbo']}
        if not live:
            continue
        now = time.time()
        if starts <= rounds_done:
            # countdown (before the first start, or the next round's
            # countdown after a banner): a new bot every --follow s
            if now - last > a.follow or target not in live:
                later = [n for n in sorted(live) if n > target]
                target = (later or sorted(live))[0]
                etrig.cmd('follow %d' % target)
                last = now
            continue
        # a new kill line: stay on the killer for --streak s
        kills = re.findall(r'VG_OITC: round=\d+ kill killer=(\d+)', text)
        if len(kills) > kills_seen:
            kills_seen = len(kills)
            k = int(kills[-1])
            if k in live:
                streak = (k, now + a.streak)
        # the bot closest to an enemy (other team), and how close; a
        # loaded pistol in his hands makes him count as closer
        def near(n):
            foes = [m for m, s in live.items() if s['team'] != live[n]['team']]
            d = min((_dist(live[n]['pos'], live[m]['pos']) for m in foes), default=1e9)
            return d * (a.loaded if live[n]['weapon'] in PISTOLS else 1.0)
        best = min(live, key=near)
        if streak[0] in live and now < streak[1]:
            want = streak[0]
        elif target not in live:
            want = best                     # he died or is out: move on now
        elif near(target) - near(best) > a.margin and now - last > a.hold:
            want = best
        else:
            want = target
        if want != target:
            target = want
            etrig.cmd('follow %d' % target)
            last = now
            # where the camera went, in seconds since the record started
            # (about demo time): finding the moments in the footage
            print('%7.1f follow %d%s' % (now - t0, target, ' (killer)' if target == streak[0] else ''),
                  flush=True)
    etrig.cmd('stoprecord')
    print('recorded %s: %.0f s, rounds ended %d' % (a.name, time.time() - t0, rounds_done))


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('--map', default='oasis', help='a stock map with an Omni-bot nav (oasis, goldrush, radar, ...)')
    p.add_argument('--name', default='vg-oitc')
    p.add_argument('--bots', type=int, default=12)
    p.add_argument('--rounds', type=int, default=2, help='rounds per demo')
    p.add_argument('--prep', type=int, default=8, help='vg_mode_oitc_preptime (s)')
    p.add_argument('--roundtime', type=int, default=150, help='vg_mode_oitc_roundtime (s)')
    p.add_argument('--hurryup', type=int, default=75, help='vg_mode_oitc_hurryup (s)')
    p.add_argument('--follow', type=float, default=3.0, help='countdown: seconds per followed bot')
    p.add_argument('--hold', type=float, default=5.0, help='round: shortest time on one bot before a closer one takes over')
    p.add_argument('--margin', type=float, default=400.0, help='round: how much closer (units) the new bot must be')
    p.add_argument('--loaded', type=float, default=0.6,
                   help='round: distance factor for a bot with the pistol in his hands (< 1 = preferred)')
    p.add_argument('--streak', type=float, default=6.0, help='round: seconds on a bot right after his kill')
    p.add_argument('--max', type=float, default=420.0, help='longest recording (s)')
    p.add_argument('--no-setup', action='store_true', help='reuse the running rig')
    a = p.parse_args(argv)
    if not a.no_setup:
        setup(a)
    record(a)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
