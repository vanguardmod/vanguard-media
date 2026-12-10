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
"""clip_hnsround - bot-only Hide 'n Seek rounds recorded as a DEMO.

Footage for the Hide 'n Seek gameplay video (trailer_music.py, cut
"hns"): a whole round seen from the outside - the hide phase with its
countdown and the hiders running off with their knives, the seekers
released ("SEEK!"), the hunt, the finds and the round banner.

Why a demo and not a live capture: render.py replays a demo frame-exact
at 1920x1080 and 30 fps, so the footage is sharp and smooth; a live
capture with the software renderer only manages 720p in slow motion
(see live.py). The only thing a demo cannot show is the hider cam and
the seekers' blindfold (cgame draws both for the live player only,
CG_VG_HideCam_Active / CG_VG_Hns_DrawBlind check cg.demoPlayback), so
those come from clip_hns.py / clip_hnslive.py.

The players are Omni-bots only (`vg_fun_hns_bots 2`: bots in both
roles; a bot hider does not hide, it runs its map goals, which reads as
fleeing on video). VGTester is a spectator and the recipe chooses whom
he follows, from `vg_funtest show all` (team and position per slot,
devmap cheats) and the round lines in games.log:

- hide phase: a hider, a new one every --follow seconds (the seekers
  stand frozen at their spawn, nothing to see there);
- seek phase: the seeker who is closest to a living hider, checked every
  2 s and only switched when another one is clearly closer (a hunt, a
  near miss or a find is what the video needs, not a seeker walking an
  empty corridor);
- after "round=N end": nobody new, the round banner stays on screen for
  vg_fun_hns_endtime seconds and the demo stops a moment later.

Usage:  clip_hnsround.py [--map oasis] [--name vg-hns-oasis]
                         [--seekers 3] [--hide 20] [--seek 60]
                         [--infect 1] [--rounds 1] [--no-setup]
        then: render.py <name> --encode ... --set cg_drawSpectatorNames 0
"""
import argparse
import math
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import etrig  # noqa: E402


def sets(a):
    # every Hide 'n Seek cvar the take relies on is set explicitly: the
    # fun cvars are archived in the server homepath, an old take's value
    # would otherwise leak in
    return ['+set', 'vg_fun', '1', '+set', 'vg_mode', 'hns',
            '+set', 'vg_fun_tripmines', '0',
            '+set', 'vg_fun_hns_bots', '2',
            '+set', 'vg_fun_hns_seekers', str(a.seekers),
            '+set', 'vg_fun_hns_hidetime', str(a.hide),
            '+set', 'vg_fun_hns_seektime', str(a.seek),
            '+set', 'vg_fun_hns_endtime', '8',
            '+set', 'vg_fun_hns_infect', str(a.infect),
            '+set', 'vg_fun_hns_seeker_respawn', '3000',
            '+set', 'vg_fun_hns_hidecam', '1',
            # no rooster taunt: the video runs on music only, and the
            # radar pings are drawn for the seekers' own clients only
            '+set', 'vg_fun_hns_taunt', '0',
            '+set', 'vg_fun_hns_maxrounds', '0',
            '+set', 'g_teamForceBalance', '0']


def setup(a):
    at = etrig.log_size(etrig.games_log())
    etrig.server_up(a.map, sets(a))
    time.sleep(3)
    # Hide 'n Seek turns Omni-bot's own balancing off by itself; the
    # squad is added by hand so the count is the same every take
    etrig.rcon('bot maxbots -1')
    etrig.rcon('bot kickall')
    time.sleep(1)
    # bot addbot <team 1=Axis 2=Allies> <class 0..4>; the mode re-picks
    # the teams at every round start (pick mode), the class only decides
    # the seekers' weapons (hiders get the knife)
    for team in (1, 2):
        for cls in (0, 1, 2, 3, 4, 1):
            etrig.rcon('bot addbot %d %d' % (team, cls))
            time.sleep(0.3)
    etrig.client_up('en')
    time.sleep(8)
    etrig.cmd('team s')
    if not etrig.wait_log(etrig.games_log(), r'VG_HnS: round=\d+ start', 120, at):
        print('Hide n Seek did not start a round (see games.log)')


def _dist(p, q):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(p, q)))


def record(a):
    gl = etrig.games_log()
    at = etrig.log_size(gl)
    etrig.cmd('record %s' % a.name)
    time.sleep(0.5)
    # a fresh round, so the demo starts with the full hide countdown
    etrig.rcon('!mode restart')
    seekteam = None
    phase = 'wait'
    target = -1
    last = 0.0
    ended_at = None
    rounds_done = 0
    t0 = time.time()
    while time.time() - t0 < a.max:
        time.sleep(0.5)
        with open(gl, errors='replace') as f:
            f.seek(at)
            text = f.read()
        # the newest round line decides the phase (the log is read from
        # this take's offset on, an older run's lines never count)
        ev = re.findall(r'VG_HnS: round=(\d+) (start seekteam=(\w+)|seek|end winner=(\w+))', text)
        # rounds that really ended (an aborted round - "!mode restart"
        # cancels the running one - has winner=none and does not count)
        done = sorted({int(e[0]) for e in ev if e[3] and e[3] != 'none'})
        if len(done) > rounds_done:
            rounds_done = len(done)
            ended_at = time.time()
        # the last wanted round has ended: keep the banner (endtime 8 s)
        # in the demo, then stop - checked before the phase below, as
        # the next round starts by itself while the banner still shows
        if rounds_done >= a.rounds and time.time() - ended_at > 9.0:
            break
        if ev:
            last_ev = ev[-1]
            if last_ev[1].startswith('start'):
                seekteam = 1 if last_ev[2] == 'axis' else 2
                if phase != 'hide':
                    phase, last = 'hide', 0.0
            elif last_ev[1] == 'seek':
                if phase != 'seek':
                    phase, last = 'seek', 0.0
            else:
                phase = 'end'
        if phase == 'end':
            # nobody new to follow while the banner shows
            continue
        if phase not in ('hide', 'seek') or seekteam is None:
            continue
        sl = etrig.slots()
        live = {n: s for n, s in sl.items() if s['team'] in (1, 2) and s['health'] > 0 and not s['limbo']}
        hiders = [n for n, s in live.items() if s['team'] != seekteam]
        seekers = [n for n, s in live.items() if s['team'] == seekteam]
        if phase == 'hide':
            if hiders and (time.time() - last > a.follow or target not in hiders):
                # the next hider in slot order, so the takes vary
                later = [n for n in hiders if n > target]
                target = (later or hiders)[0]
                etrig.cmd('follow %d' % target)
                last = time.time()
            continue
        # seek phase: the seeker closest to any living hider
        if not seekers or not hiders:
            continue
        best, bd = None, 1e9
        for s in seekers:
            d = min(_dist(live[s]['pos'], live[h]['pos']) for h in hiders)
            if d < bd:
                best, bd = s, d
        cur = None
        if target in seekers:
            cur = min(_dist(live[target]['pos'], live[h]['pos']) for h in hiders)
        # hysteresis: keep the current seeker unless another one is
        # clearly closer, and never switch more often than every 3 s
        # (rapid camera jumps are unwatchable)
        if target not in seekers or (cur - bd > 400 and time.time() - last > 3.0):
            if best != target:
                target = best
                etrig.cmd('follow %d' % target)
                last = time.time()
    etrig.cmd('stoprecord')
    print('recorded %s: %.0f s, rounds ended %d' % (a.name, time.time() - t0, rounds_done))


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('--map', default='oasis', help='a map with an Omni-bot nav (oasis, radar, adlernest_hns, ...)')
    p.add_argument('--name', default='vg-hns')
    p.add_argument('--seekers', type=int, default=3)
    p.add_argument('--hide', type=int, default=20, help='vg_fun_hns_hidetime (s)')
    p.add_argument('--seek', type=int, default=60, help='vg_fun_hns_seektime (s)')
    p.add_argument('--infect', type=int, default=1, help='vg_fun_hns_infect')
    p.add_argument('--rounds', type=int, default=1, help='rounds per demo')
    p.add_argument('--follow', type=float, default=6.0, help='hide phase: seconds per followed hider')
    p.add_argument('--max', type=float, default=240.0, help='longest recording (s)')
    p.add_argument('--no-setup', action='store_true', help='reuse the running rig')
    a = p.parse_args(argv)
    if not a.no_setup:
        setup(a)
    record(a)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
