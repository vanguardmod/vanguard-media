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
"""live - capture the LIVE client with the engine's cl_avidemo.

Why: a demo cannot show everything. The menus are not part of a demo,
and the Hide 'n Seek hider cam is drawn by cgame only for the live
player (CG_VG_HideCam_Active returns false in demo playback). For these
the engine's other capture path is used: `cl_avidemo 30` with
`cl_forceavidemo 1` and `cl_avidemotype 2` writes the same AVI with sound
as `video`, from the running client, one frame per 1/30 s of client
time. The difference to render.py: the game keeps running against the
server, so the client must manage 30 fps or the motion stutters (choose
a smaller VGV_WIDTH/VGV_HEIGHT for heavy scenes); menus are not affected.

The engine names the file itself: videos/_0000.avi (the demo name is
empty when live), then _0001.avi, ... and splits it at 2 GB like render.

Usage (as a module):
  live.client_args()   extra command line words: capture from the very
                       first frame (for the menus, where key binds do
                       not work and nothing can start it later)
  live.start()         start capturing now (in game, via the F9 bind)
  live.stop()          `stopvideo` (in game, via the F9 bind)
  live.parts(at)       the AVI parts written since client.log offset <at>
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import etrig  # noqa: E402

FPS = 30
# com_maxfps = the capture rate: rendering faster than 30 fps would run
# the forced 1/30 s client clock ahead of real time
SETTINGS = [('cl_avidemotype', '2'), ('cl_aviFrameRate', str(FPS)), ('com_maxfps', str(FPS)),
            ('cl_forceavidemo', '1')]


def client_args():
    args = []
    for k, v in SETTINGS + [('cl_avidemo', str(FPS))]:
        args += ['+set', k, v]
    return args


def start():
    return etrig.cmd('; '.join('%s %s' % kv for kv in SETTINGS) + '; cl_avidemo %d' % FPS)


def stop():
    return etrig.cmd('stopvideo; cl_forceavidemo 0; com_maxfps 125')


def parts(at=0):
    out = []
    home = etrig.cfg('CLIHOME')
    try:
        with open(etrig.client_log(), errors='replace') as f:
            f.seek(at)
            for m in re.finditer(r'Wrote (\d+):(\d+) \(v:a\) frames to: (\S+?\.avi_*)(?![_\w])', f.read()):
                out.append(os.path.join(home, 'vanguard', m.group(3)))
    except FileNotFoundError:
        pass
    return out
