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
"""clip_gungame - record the Gun Game demo (vg_mode gungame).

What the clip shows: VGTester (Axis) races a short 4-step ladder
(MP40 -> FG42 -> Panzerfaust -> knife) against three Allied Omni-bots:
the round countdown, the step-up HUD line after every kill ("Step 2/4
FG42 next: ..."), the weapon swapping in his hands, "LAST STEP" on the
knife step, and the round winner banner.

Why it is scripted like this:
- A short ladder (4 steps, 1 kill per step) so the whole race fits a
  20-30 s clip; the default ladder has 16 steps.
- The bots are all Allies and VGTester has god + notarget: bots fighting
  each other would also climb the ladder, and a bot that wins first ends
  the clip early. notarget = they do not shoot him, so his kills are not
  interrupted.
- Each victim bot is teleported in front of VGTester with the sv_cheats
  test tool `vg_funtest tp`, then VGTester really fires. Bots never stand
  still, so when the shot misses, `vg_funtest hurt` finishes the kill
  with the means of death of the step weapon - the same code path a real
  hit takes (Gun Game counts the kill by its means of death).

Output: <homepath>/vanguard/demos/<name>.dm_84 (render it with render.py).
Usage:  clip_gungame.py [--name vg-gungame]  (rig must be down; it starts
        its own server + client and leaves them running)
"""
import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import etrig  # noqa: E402

LADDER = 'mp40 fg42 panzer knife'
# means of death per step (bg_public.h meansOfDeath_t): MP40, FG42,
# Panzerfaust, knife
MOD = [8, 13, 15, 5]
# VGTester stands in the temple ruin of oasis and looks east; victims are
# put DIST units in front of him, facing him
ME = (728, 2184, -470)
DIST = [230, 260, 420, 48]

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
        '+set', 'vg_mode_gungame_teamwin', '1']


def setup():
    # games.log is appended across server runs: only new lines count
    at = etrig.log_size(etrig.games_log())
    etrig.server_up('oasis', SETS)
    time.sleep(3)
    etrig.rcon('bot maxbots -1')
    etrig.rcon('bot kickall')
    etrig.rcon('bot balanceteams 0')
    etrig.rcon('g_teamForceBalance 0')
    time.sleep(1)
    for _ in range(3):
        etrig.rcon('bot addbot 2')
    etrig.client_up('en')
    time.sleep(8)
    etrig.cmd('team r')
    time.sleep(3)
    # the bots may have been balanced onto Axis: force every bot to Allies
    for slot, st in etrig.slots().items():
        if slot != 0 and st['team'] != 2:
            etrig.rcon('forceteam %d allies' % slot)
    time.sleep(3)
    # Gun Game begins when the server's warm-up is over (it only runs in
    # GS_PLAYING); the clip records that very first round, so the HUD says
    # "round 1"
    if not etrig.wait_log(etrig.games_log(), r'VG_GunGame: begin', 120, at):
        print('Gun Game did not begin (see games.log)')


def victims():
    return [s for s, st in sorted(etrig.slots().items()) if s != 0 and st['team'] == 2]


def kill(step, victim):
    x, y, z = ME
    etrig.rcon('vg_funtest tp %d %d %d %d 180' % (victim, x + DIST[step], y, z), 0.05)
    time.sleep(0.1)
    etrig.fire(0.7 if step in (0, 1) else 0.3)
    time.sleep(0.5 if step == 2 else 0.1)
    st = etrig.slots().get(victim)
    if st and st['health'] > 0:
        etrig.rcon('vg_funtest hurt %d 0 1000 %d' % (victim, MOD[step]), 0.05)


def record(name, restart):
    gl = etrig.games_log()
    at = etrig.log_size(gl)
    if not restart:
        # a demo that starts in the very frame the warm-up ends keeps the
        # "WARMUP: Match begins now!" text on screen during playback (the
        # demo's first gamestate still says warm-up); 1.5 s later it is
        # clean and the 5 s round countdown is still running
        time.sleep(1.5)
    etrig.cmd('record %s' % name)
    if restart:
        # another take on a running rig: "!mode restart" cancels the
        # running round and starts a new one with its countdown,
        # everybody back on step 1 (the HUD then counts on: "round 2").
        # Not map_restart: that puts the server into warm-up, and Gun
        # Game only runs in GS_PLAYING. rounds 0 = endless rounds, so
        # the restarted round never ends the map.
        time.sleep(0.5)
        etrig.rcon('!mode restart')
        time.sleep(1.0)
    # god/notarget are lost on every respawn: set them after the
    # countdown's respawn
    etrig.ensure_flag('god', 'godmode')
    etrig.ensure_flag('notarget', 'notarget')
    etrig.rcon('vg_funtest tp 0 %d %d %d 0' % ME)
    if not etrig.wait_log(gl, r'VG_GunGame: round=\d+ start', 20, at):
        print('no round start in games.log')
    # the round start respawns everybody once more (seen in the first
    # takes: god was gone and a bot shot VGTester): set them again
    time.sleep(0.5)
    etrig.ensure_flag('god', 'godmode')
    etrig.ensure_flag('notarget', 'notarget')
    etrig.rcon('vg_funtest tp 0 %d %d %d 0' % ME)
    time.sleep(1.0)
    for step in range(4):
        st = etrig.slots()
        vs = [v for v in sorted(st) if v != 0 and st[v]['team'] == 2]
        # alive victims only (one may still be waiting for its respawn)
        alive = [v for v in vs if st[v]['health'] > 0]
        kill(step, (alive or vs)[0])
        # the HUD line and the weapon swap need a moment on screen
        time.sleep(1.6)
    if not etrig.wait_log(gl, r'VG_GunGame: round=\d+ end winner=0', 10, at):
        print('VGTester did not win the round (see games.log)')
    time.sleep(7)
    etrig.cmd('stoprecord')
    time.sleep(1)


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('--name', default='vg-gungame')
    p.add_argument('--no-setup', action='store_true', help='reuse the running rig')
    a = p.parse_args(argv)
    if not a.no_setup:
        setup()
    record(a.name, restart=a.no_setup)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
