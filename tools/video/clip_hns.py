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
"""clip_hns - LIVE capture of the Hide 'n Seek hide phase and hider cam.

What the clip shows: VGTester hides in a dark room of oasis during the
hide phase ("HIDE! The seekers come in 0:..", knife only), crouches,
presses F5: the view switches to the hider cam, a third-person camera
around his own body with the "HIDER CAM" hint and the visibility meter
("Visibility: low"), zooms out and turns once around him - the camera
stops at the walls - then F5 again, back to first person.

Why live and not a demo: cgame draws the hider cam only for the live
player; in demo playback it shows the normal view (CG_VG_HideCam_Active,
"A demo replays the server's vghc commands, but its usercmds are not
the viewer's mouse"). So this clip is captured with live.py while the
game runs, at 1280x720 so the software renderer keeps 30 fps.

The cam is toggled with the real default key F5; the zoom with
`vg_hidecam out` (the command the mouse wheel also drives), the orbit
with relative mouse motion. No menu is touched.

Usage:  clip_hns.py [--lang en|de] [--no-setup]
        -> prints the AVI part(s); encode them with encode.py
"""
import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import etrig  # noqa: E402
import live  # noqa: E402

# live capture needs >= 30 fps from the software renderer: 720p
etrig.CONFIG['WIDTH'] = int(os.environ.get('VGV_LIVE_WIDTH', '1280'))
etrig.CONFIG['HEIGHT'] = int(os.environ.get('VGV_LIVE_HEIGHT', '720'))

HIDE = (6990, 4860, -440, 340)   # the dark Axis spawn room (as in the GIF)

# The software renderer manages only ~13-19 fps live, even at 720p, and a
# live capture needs one rendered frame per 1/30 s of game time (else the
# client clock is re-synced to the server and the clip jumps). So the
# server runs in slow motion during the take (sv_cheats `timescale`):
# 0.6 x real time needs 18 fps (measured ~19 fps for this scene with
# mod v0.19.0; with 0.4 the clip ran slower than the game, with a
# timescale above the client's fps / 30 it jumps). The sound is
# captured per video frame, so it plays at normal speed in the clip.
SLOW = float(os.environ.get('VGV_LIVE_TIMESCALE', '0.6'))

SETS = ['+set', 'vg_fun', '1', '+set', 'vg_mode', 'hns',
        '+set', 'vg_fun_tripmines', '0',
        '+set', 'vg_fun_hns_hidecam', '1',
        '+set', 'vg_fun_hns_seekers', '2',
        '+set', 'vg_fun_hns_bots', '1',
        '+set', 'vg_fun_hns_hidetime', '60',
        '+set', 'vg_fun_hns_seektime', '120',
        '+set', 'vg_fun_hns_taunt', '0']


def setup(lang):
    # games.log is appended across server runs: only lines after this
    # offset count (the first take matched an old "round=1 start")
    at = etrig.log_size(etrig.games_log())
    etrig.server_up('oasis', SETS)
    time.sleep(3)
    etrig.rcon('bot maxbots 6')
    etrig.client_up(lang)
    time.sleep(8)
    etrig.cmd('team b')
    # Hide 'n Seek starts its first round after the warm-up
    etrig.wait_log(etrig.games_log(), r'VG_HnS: round=\d+ start', 120, at)


def record(lang):
    def wait(t):
        # scripted waits are in GAME seconds (see SLOW)
        time.sleep(t / SLOW)

    # a fresh round: hide phase with its full countdown
    etrig.rcon('!mode restart', 0.05)
    # the restart re-assigns the teams: the "has joined the ... team"
    # popups must fade before the capture starts
    time.sleep(8.0)
    etrig.rcon('vg_funtest tp 0 %d %d %d %d' % HIDE, 0.05)
    time.sleep(1.0)
    etrig.rcon('timescale %g' % SLOW, 0.05)
    cat = etrig.log_size(etrig.client_log())
    live.start()
    wait(3.0)                          # the hide phase, first person
    etrig.cmd('+movedown')             # crouch (held)
    wait(1.5)
    etrig.key('F5')                    # hider cam on (its default key)
    wait(2.0)
    for _ in range(4):                 # zoom out like the mouse wheel
        etrig.cmd('vg_hidecam out')
        wait(0.35)
    wait(0.8)
    for _ in range(60):                # one turn around the body
        etrig.mouse_rel(25, 0)
        wait(0.1)
    wait(1.0)
    etrig.key('F5')                    # back to first person
    wait(2.5)
    live.stop()
    etrig.rcon('timescale 1', 0.05)
    etrig.cmd('-movedown')
    time.sleep(3)
    for p in live.parts(cat):
        print(p)


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('--lang', default='en')
    p.add_argument('--no-setup', action='store_true')
    a = p.parse_args(argv)
    if not a.no_setup:
        setup(a.lang)
    record(a.lang)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
