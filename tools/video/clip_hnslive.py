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
"""clip_hnslive - LIVE Hide 'n Seek round as the hider, until the banner.

Footage for the Hide 'n Seek gameplay video (trailer_music.py, cut
"hns"), the part a demo cannot show (clip_hnsround.py explains why):
VGTester is the only hider against Omni-bot seekers
(`vg_fun_hns_bots 1`: bots always seek). The take runs through a whole
round in first person:

1. hide phase: he is put on his hiding spot (vg_funtest tp), crouches and checks the spot with the hider cam (F5) - the
   visibility meter in the corner says how well he is hidden;
2. "SEEK!": the seekers come; with `vg_fun_hns_hidecam 2` the cam is
   allowed in the seek phase too (time limit, cooldown), so he looks
   out again while they search - the near misses;
3. the round ends: found (the seekers win) or the time is up (the
   hider survives); the banner is captured, then the take stops.

With --seeker the take is the other side instead: VGTester seeks
(team mode, `vg_fun_hns_seekers 0`, the Axis always seek, bots hide):
the last seconds of the blindfold - a black screen with the countdown,
which no demo shows - then "SEEK!", the picture comes back and he
sprints off into the map.

Live, so in slow motion like clip_hns.py (SLOW, see there) at 720p.
The waits are in game seconds. No menu is touched; the cam uses its
real default key F5, the zoom the command its mouse wheel drives.

Usage:  clip_hnslive.py [--map oasis] [--spot x y z yaw] [--seek 40]
                        [--bots 4] [--lure x y z yaw] [--seeker] [--no-setup]
        -> prints the AVI part(s); encode them with encode.py
"""
import argparse
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import etrig  # noqa: E402
import live  # noqa: E402

etrig.CONFIG['WIDTH'] = int(os.environ.get('VGV_LIVE_WIDTH', '1280'))
etrig.CONFIG['HEIGHT'] = int(os.environ.get('VGV_LIVE_HEIGHT', '720'))
SLOW = float(os.environ.get('VGV_LIVE_TIMESCALE', '0.6'))

# oasis: the dark Axis spawn room of clip_hns.py (the meter says "low")
SPOT = (6990, 4860, -440, 340)


def sets(a):
    return ['+set', 'vg_fun', '1', '+set', 'vg_mode', 'hns',
            '+set', 'vg_fun_tripmines', '0',
            # 2: the cam also works while the seekers search (5 s per
            # use, 10 s cooldown) - the look-out shots of step 2
            '+set', 'vg_fun_hns_hidecam', '2',
            '+set', 'vg_fun_hns_hidecam_time', '6',
            '+set', 'vg_fun_hns_hidecam_cooldown', '8',
            '+set', 'vg_fun_hns_seekers', '2',
            '+set', 'vg_fun_hns_bots', '1',
            '+set', 'vg_fun_hns_hidetime', str(a.hide),
            '+set', 'vg_fun_hns_seektime', str(a.seek),
            '+set', 'vg_fun_hns_endtime', '8',
            '+set', 'vg_fun_hns_infect', '1',
            '+set', 'vg_fun_hns_taunt', '0',
            '+set', 'g_teamForceBalance', '0']


def seeker_sets(a):
    # team mode, no swap: the Axis seek every round, so VGTester (Axis)
    # is a seeker for sure; bots in both roles, the Allied bots hide
    return ['+set', 'vg_fun', '1', '+set', 'vg_mode', 'hns',
            '+set', 'vg_fun_tripmines', '0',
            '+set', 'vg_fun_hns_seekers', '0',
            '+set', 'vg_fun_hns_seekerteam', '1',
            '+set', 'vg_fun_hns_swap', '0',
            '+set', 'vg_fun_hns_bots', '2',
            '+set', 'vg_fun_hns_blind', '1',
            '+set', 'vg_fun_hns_hidetime', str(a.hide),
            '+set', 'vg_fun_hns_seektime', str(a.seek),
            '+set', 'vg_fun_hns_taunt', '0',
            '+set', 'g_teamForceBalance', '0']


def seeker_setup(a):
    at = etrig.log_size(etrig.games_log())
    etrig.server_up(a.map, seeker_sets(a))
    time.sleep(3)
    etrig.rcon('bot maxbots -1')
    etrig.rcon('bot kickall')
    time.sleep(1)
    for team, cls in ((1, 1), (2, 0), (2, 1), (2, 3), (2, 4), (2, 0)):
        etrig.rcon('bot addbot %d %d' % (team, cls))
        time.sleep(0.3)
    etrig.client_up('en')
    time.sleep(8)
    etrig.cmd('team r 1')            # Axis medic: the seekers' side
    etrig.wait_log(etrig.games_log(), r'VG_HnS: round=\d+ start', 120, at)


def seeker_record(a):
    def wait(t):
        time.sleep(t / SLOW)

    gl = etrig.games_log()
    etrig.rcon('!mode restart', 0.05)
    at = etrig.log_size(gl)
    st = etrig.wait_log(gl, r'VG_HnS: round=\d+ start', 30, at)
    t_start = time.time()
    # the blindfold's last ~7 s: start the capture that long before the
    # release (real seconds until then, minus the 7 game seconds)
    time.sleep(max(0.0, a.hide - 7.0 - (time.time() - t_start) - 1.0))
    etrig.rcon('timescale %g' % SLOW, 0.05)
    cat = etrig.log_size(etrig.client_log())
    live.start()
    etrig.wait_log(gl, r'VG_HnS: round=\d+ seek', 30 / SLOW, at)
    wait(0.8)
    # released: sprint out, the view sweeping a little like a searcher
    etrig.cmd('+sprint; +forward')
    for dx in [-14] * 15 + [14] * 15 + [-8] * 15:
        etrig.mouse_rel(dx, 0)
        wait(0.2)
    etrig.cmd('-forward; -sprint')
    wait(1.0)
    live.stop()
    etrig.rcon('timescale 1', 0.05)
    print('round start: %s' % (st.group(0) if st else 'not seen'))
    time.sleep(3)
    for p in live.parts(cat):
        print(p)


def my_slot():
    """VGTester's client number from the server's status list (the bots
    may join before or after him, so it is not always 0)."""
    m = re.search(r'^\s*(\d+)\s+-?\d+\s+\d+\s+%s\b' % etrig.cfg('NAME'), etrig.rcon('status'), re.M)
    return int(m.group(1)) if m else 0


def setup(a):
    at = etrig.log_size(etrig.games_log())
    etrig.server_up(a.map, sets(a))
    time.sleep(3)
    etrig.rcon('bot maxbots -1')
    etrig.rcon('bot kickall')
    time.sleep(1)
    for i in range(a.bots):
        etrig.rcon('bot addbot %d %d' % (1 + i % 2, (0, 1, 3, 4)[i % 4]))
        time.sleep(0.3)
    etrig.client_up('en')
    time.sleep(8)
    etrig.cmd('team b')
    etrig.wait_log(etrig.games_log(), r'VG_HnS: round=\d+ start', 120, at)


def record(a):
    def wait(t):
        # scripted waits are in GAME seconds (see SLOW)
        time.sleep(t / SLOW)

    gl = etrig.games_log()
    me = my_slot()
    etrig.rcon('!mode restart', 0.05)
    at = etrig.log_size(gl)
    # the restart re-assigns the teams: the join popups must fade first
    time.sleep(6.0)
    etrig.rcon('timescale %g' % SLOW, 0.05)
    cat = etrig.log_size(etrig.client_log())
    live.start()
    # 1. straight onto the spot: the hiders running off are in the demo
    # footage (clip_hnsround.py); a scripted sprint from the spawn only
    # ran into the first wall
    etrig.rcon('vg_funtest tp %d %d %d %d %d' % ((me,) + tuple(a.spot)), 0.05)
    wait(1.0)
    etrig.cmd('+movedown')                 # crouch (held all round)
    wait(1.0)
    etrig.key('F5')                        # hider cam
    wait(1.5)
    for _ in range(4):
        etrig.cmd('vg_hidecam out')
        wait(0.3)
    for _ in range(40):                    # once around the body
        etrig.mouse_rel(36, 0)
        wait(0.1)
    etrig.key('F5')
    # the cam turned the view: put him back on the spot, facing out of
    # the window (the tp sets the view angles too)
    etrig.rcon('vg_funtest tp %d %d %d %d %d' % ((me,) + tuple(a.spot)), 0.05)
    # 2. wait for "SEEK!" in first person, then look out now and then
    etrig.wait_log(gl, r'VG_HnS: round=\d+ seek', (a.hide + 10) / SLOW, at)
    if a.lure:
        # Omni-bot runs its map goals, it does not search: left alone the
        # seekers never pass the hider's window. One seeker is put on
        # --lure a few seconds into the hunt and walks on from there -
        # the near miss (or the find, if he looks the right way).
        wait(3.0)
        st = re.search(r'VG_HnS: round=\d+ start seekteam=(\w+)', open(gl, errors='replace').read()[at:])
        seekteam = 1 if st and st.group(1) == 'axis' else 2
        seekers = [n for n, s in etrig.slots().items() if s['team'] == seekteam and n != me]
        if seekers:
            etrig.rcon('vg_funtest tp %d %d %d %d %d' % ((seekers[0],) + tuple(a.lure)), 0.05)
    end = None
    looks = 0
    t_seek = time.time()
    while time.time() - t_seek < (a.seek + 15) / SLOW:
        end = etrig.wait_log(gl, r'VG_HnS: round=\d+ end winner=(\w+) reason=(\w+)', 0.01, at)
        if end:
            break
        # a look-out every ~14 game seconds (cooldown 8 + use 6): the
        # cam swings left and back right, so he faces the window again
        if time.time() - t_seek > (6 + looks * 14) / SLOW:
            etrig.key('F5')
            for dx in [-30] * 12 + [30] * 12:
                etrig.mouse_rel(dx, 0)
                wait(0.2)
                if etrig.wait_log(gl, r'VG_HnS: round=\d+ (end|found)', 0.01, at):
                    break
            etrig.key('F5')
            looks += 1
        wait(0.5)
    # 3. the banner (endtime 8 s)
    wait(7.0)
    live.stop()
    etrig.rcon('timescale 1', 0.05)
    etrig.cmd('-movedown')
    print('round end: %s' % (end.group(0) if end else 'not seen'))
    time.sleep(3)
    for p in live.parts(cat):
        print(p)


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('--map', default='oasis')
    p.add_argument('--spot', type=int, nargs=4, default=SPOT, metavar=('X', 'Y', 'Z', 'YAW'))
    p.add_argument('--lure', type=int, nargs=4, metavar=('X', 'Y', 'Z', 'YAW'),
                   help='put one seeker here 3 s into the hunt (outside the window)')
    p.add_argument('--hide', type=int, default=20)
    p.add_argument('--seek', type=int, default=40)
    p.add_argument('--bots', type=int, default=4)
    p.add_argument('--seeker', action='store_true', help='the seeker side: blindfold, release, sprint')
    p.add_argument('--no-setup', action='store_true')
    a = p.parse_args(argv)
    if a.seeker:
        if not a.no_setup:
            seeker_setup(a)
        seeker_record(a)
        return 0
    if not a.no_setup:
        setup(a)
    record(a)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
