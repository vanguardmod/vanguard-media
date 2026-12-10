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
"""clip_battle - record a bot-only Gun Game round, watched as a spectator.

What the footage shows: twelve Omni-bots (6 Axis, 6 Allies) fight a Gun
Game round (oasis, or another stock map with --map) with an explosive ladder (SMG -> Panzerfaust ->
flamethrower -> rifle grenade -> Panzerfaust -> MG); VGTester is a
spectator who follows one bot after another (`follownext` every few
seconds), so the demo holds many short first-person fights from
different bots, weapon swaps on every kill, rockets, fire and the
round-winner banner. render.py can play the same demo more than once:
with the HUD, and clean (`--set cg_draw2D 0`). Always render it with
`--set cg_drawSpectatorNames 0`: in demo playback cgame draws every
player's name over his head, huge when he is close to the camera.
(cg_thirdPerson has no effect while following in a demo.)

Why like this:
- The music trailer needs ~2 minutes of varied action, and a demo is
  rendered frame-exact at 1080p (render.py) - live capture of a fight
  would stutter at the software renderer's frame rate.
- Bots only: no scripted kills needed, the round plays itself. VGTester
  stays a spectator, so his name never appears in the kill feed.
- An explosive ladder: Panzerfaust, flamethrower and rifle grenades
  look better in a trailer than rifle fire, and every kill moves the
  killer one weapon on (killsperstep 1), so weapons change often.
- 6 steps: with twelve bots one wins in about one to two minutes; the
  recording stops at the round end (games.log "round=N end") plus the
  winner banner, or after --max seconds.

Output: <homepath>/vanguard/demos/<name>.dm_84 (render with render.py).
Usage:  clip_battle.py [--name vg-battle] [--map oasis] [--max 150] [--follow 6]
        [--no-setup]   (rig must be down unless --no-setup)
"""
import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import etrig  # noqa: E402

LADDER = 'smg panzer flamer riflenade panzer mg'
SETS = ['+set', 'vg_fun', '1', '+set', 'vg_mode', 'gungame',
        '+set', 'vg_mode_gungame_ladder', LADDER,
        '+set', 'vg_mode_gungame_killsperstep', '1',
        '+set', 'vg_mode_gungame_rounds', '0',
        '+set', 'vg_mode_gungame_preptime', '5',
        '+set', 'vg_mode_gungame_endtime', '8',
        '+set', 'vg_mode_gungame_respawn', '2',
        '+set', 'vg_mode_gungame_minplayers', '2',
        '+set', 'vg_mode_gungame_knifesteal', '1',
        '+set', 'vg_mode_gungame_suicidedemote', '0',
        '+set', 'vg_mode_gungame_teamwin', '0',
        '+set', 'g_teamForceBalance', '0']


def setup(lang='en', mapname='oasis'):
    at = etrig.log_size(etrig.games_log())
    etrig.server_up(mapname, SETS)
    time.sleep(3)
    etrig.rcon('bot maxbots -1')
    etrig.rcon('bot kickall')
    etrig.rcon('bot balanceteams 1')
    time.sleep(1)
    # bot addbot <team 1=Axis 2=Allies> <class 0..4>: a mixed squad per
    # side (the class only decides the spawn kit; Gun Game hands out the
    # ladder weapon)
    for team in (1, 2):
        for cls in (0, 1, 2, 3, 4, 1):
            etrig.rcon('bot addbot %d %d' % (team, cls))
            time.sleep(0.3)
    etrig.client_up(lang)
    time.sleep(8)
    etrig.cmd('team s')
    if not etrig.wait_log(etrig.games_log(), r'VG_GunGame: begin', 120, at):
        print('Gun Game did not begin (see games.log)')


def record(name, max_s, follow_s):
    gl = etrig.games_log()
    at = etrig.log_size(gl)
    etrig.cmd('record %s' % name)
    # a fresh round, so the demo has the countdown and all bots on step 1
    time.sleep(0.5)
    etrig.rcon('!mode restart')
    time.sleep(1.0)
    etrig.cmd('follownext')
    t0 = time.time()
    last = t0
    ended = None
    while time.time() - t0 < max_s:
        time.sleep(0.5)
        if ended is None and etrig.wait_log(gl, r'VG_GunGame: round=\d+ end', 0.01, at):
            ended = time.time()
        if ended is not None:
            if time.time() - ended > 6:      # the winner banner stays a while
                break
            continue
        if time.time() - last > follow_s:
            etrig.cmd('follownext')
            last = time.time()
    etrig.cmd('stoprecord')
    print('recorded %s: %.0f s, round end %s' % (name, time.time() - t0,
                                                   'seen' if ended else 'not seen'))


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('--name', default='vg-battle')
    p.add_argument('--max', type=float, default=150.0, help='longest recording (s)')
    p.add_argument('--follow', type=float, default=6.0, help='seconds per followed bot')
    p.add_argument('--lang', default='en')
    p.add_argument('--map', default='oasis', help='a stock map with an Omni-bot nav (oasis, goldrush, radar, ...)')
    p.add_argument('--no-setup', action='store_true', help='reuse the running rig')
    a = p.parse_args(argv)
    if not a.no_setup:
        setup(a.lang, a.map)
    record(a.name, a.max, a.follow)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
