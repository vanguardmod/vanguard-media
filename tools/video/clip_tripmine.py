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
"""clip_tripmine - record the trip mine demo (vg_fun_tripmines).

What the clip shows: VGTester, an Axis engineer, selects the trip mine
(`vg_tripmine`), fires at the corridor wall - the mine sticks without a
wire ("Trip mine placed - arm it with your pliers.") - switches to the
pliers and arms it (stock pliers cursor and progress bar, "Arming trip
mine...", "Trip mine armed."); the arm beep, the red wire spans the
corridor; an Allied Omni-bot walks into the wire: click, blast, kill
feed.

Why it is scripted like this (same recipe as the trip mine GIFs in
gifs/INDEX.md):
- ONE Allied bot, a soldier: an engineer bot crouches with its pliers
  and passes under the wire. VGTester has god + notarget so the bot does
  not shoot him.
- Positions come from the oasis Axis spawn building: VGTester stands
  50 units in front of the west wall of the corridor (the mine's reach
  is 72 units), the view for the blast looks along the corridor.
- The bot is teleported next to the wire with `vg_funtest tp` (sv_cheats
  test tool); bots never walk where a script wants them.
- `vg_fun_tripmines_charge 0` only so the placement does not wait for
  the engineer's charge bar; nothing visible changes.

Output: <homepath>/vanguard/demos/<name>.dm_84 (render it with render.py).
Usage:  clip_tripmine.py [--name vg-tripmine] [--no-setup]
"""
import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import etrig  # noqa: E402

PLACE = (3610, 7310, -431, 180)     # facing the west wall, mine at ~3560
VIEW = (3790, 7290, -431, 178)      # along the corridor towards the mine
BOT_AT = (3640, 7310, -431, 90)     # on the wire, ~150 units from the camera

SETS = ['+set', 'vg_fun', '1', '+set', 'vg_mode', 'none',
        '+set', 'vg_fun_hns', '0',
        '+set', 'vg_fun_weaponwar', '',
        '+set', 'vg_fun_tripmines', '1',
        '+set', 'vg_fun_tripmines_pliers', '1',
        '+set', 'vg_fun_tripmines_charge', '0',
        '+set', 'vg_fun_tripmines_arm', '2000',
        '+set', 'vg_fun_tripmines_delay', '500',
        '+set', 'vg_fun_instantspawn', '1']


def setup():
    etrig.server_up('oasis', SETS)
    time.sleep(3)
    etrig.rcon('bot maxbots -1')
    etrig.rcon('bot kickall')
    etrig.rcon('bot balanceteams 0')
    etrig.rcon('g_teamForceBalance 0')
    time.sleep(1)
    etrig.client_up('en')
    time.sleep(8)
    # Axis engineer (class 2)
    etrig.cmd('team r 2')
    time.sleep(3)
    # Wait for the game to come up. Match on the engine's own InitGame line only;
    # the server-log signature of the anti-cheat init is intentionally not referenced
    # here so this public media tool never documents backend log lines.
    if not etrig.wait_log(etrig.games_log(), r'InitGame', 5):
        pass
    # wait for the warm-up to end (the server log says when)
    etrig.wait_log(os.path.join(etrig.cfg('WORK'), 'server.log'), r'Match begins|FIGHT|GS_PLAYING', 60)


def add_bot():
    """One Allied soldier bot; returns its slot."""
    etrig.rcon('bot addbot 2 0')
    time.sleep(3)
    for slot, st in sorted(etrig.slots().items()):
        if slot != 0:
            if st['team'] != 2:
                etrig.rcon('forceteam %d allies' % slot)
            return slot
    return None


def record(name):
    srv = os.path.join(etrig.cfg('WORK'), 'server.log')
    etrig.rcon('bot kickall')
    time.sleep(1)
    # The victim joins BEFORE the recording: its "has joined the Allied
    # team" popup must not be in the clip, and a lone Allied bot runs for
    # the oasis flag at once - its "Allies capture the Old City!" popup
    # must be over before the take, too (the second take had both).
    # god + notarget FIRST: in the second take the bot shot VGTester
    # while the script waited for the flag capture, and a dead player
    # neither places nor arms anything
    st = etrig.slots().get(0, {})
    if st.get('health', 0) <= 0:
        etrig.cmd('forcetapout')
        time.sleep(3)
    etrig.ensure_flag('god', 'godmode')
    etrig.ensure_flag('notarget', 'notarget')
    at0 = etrig.log_size(srv)
    bot = add_bot()
    if not etrig.wait_log(srv, r'capture the Old City', 90, at0):
        print('no flag capture seen; the popup may show up in the clip')
    time.sleep(2)
    etrig.rcon('vg_funtest tp 0 %d %d %d %d' % PLACE, 0.05)
    etrig.cmd('vg_tripmine')
    time.sleep(1.5)
    etrig.cmd('record %s' % name)
    # render.py loses the first ~2 s of a demo (the `wait` before
    # `video`), so the action starts 4 s into the recording
    time.sleep(4.0)
    at = etrig.log_size(srv)
    # place: one shot at the wall
    etrig.fire(0.15)
    if not etrig.wait_log(srv, r'VG_Tripmine: place', 5, at):
        print('no "VG_Tripmine: place" in server.log')
    time.sleep(1.8)
    # pliers (weapon bank 5 of the engineer) and hold fire on the mine
    etrig.cmd('weaponbank 5')
    time.sleep(1.2)
    etrig.mouse_down()
    ok = etrig.wait_log(srv, r'VG_Tripmine: arm ', 12, at)
    etrig.mouse_up()
    if not ok:
        print('the mine was not armed (no "VG_Tripmine: arm" in server.log)')
    time.sleep(0.6)
    # turn to look along the corridor (a cut in the clip)
    etrig.rcon('vg_funtest tp 0 %d %d %d %d' % VIEW, 0.05)
    etrig.cmd('weaponbank 1')
    # the arm delay (2 s) runs, then the wire appears; give it a moment
    # on screen before the bot comes
    time.sleep(4.0)
    for _ in range(4):
        etrig.rcon('vg_funtest tp %d %d %d %d %d' % ((bot,) + BOT_AT), 0.05)
        if etrig.wait_log(srv, r'VG_Tripmine: explode', 3, at):
            break
    time.sleep(3.0)
    etrig.cmd('stoprecord')
    time.sleep(1)


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('--name', default='vg-tripmine')
    p.add_argument('--no-setup', action='store_true', help='reuse the running rig')
    a = p.parse_args(argv)
    if not a.no_setup:
        setup()
    record(a.name)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
