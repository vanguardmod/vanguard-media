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
"""clip_menus - LIVE capture of a walk through the new menus (EN or DE).

What the clip shows: the main menu "server hub" (QUICK JOIN cards, news,
community, status), PLAY -> the server browser on its FAVORITES tab
(REFRESH LIST once), back with ESC, JOIN of the first card with key 1
-> in game the ESC menu overview, VOTE with its MISC / MAPS / PLAYERS
cards, then SERVER INFO.

How, and why so:
- Menus are never clicked (the ET menu cursor follows relative motion
  only; a click lands wherever the X pointer is). Every step is the
  underlined letter of a label (ETL binds it when the menu opens), ESC,
  or a card key (1-3). The letters differ per language (KEYS below);
  German menus have them since mod v0.19.0 (vanguard#146).
- No demo can contain the UI, so the client is captured live (live.py),
  from its first frame: `cl_avidemo` is set on the command line.
- The FUN card of the hub points at this rig's server through a test
  copy of ui/vg_official_servers.txt (zzz_videohub.pk3 in the client
  homepath, same idea as the main menu screenshot in menus/INDEX.md):
  the card then shows live data and key 1 really joins. CUP and
  INSANITY keep the shipped entries.
- The browser shows the FAVORITES tab with the rig server as the only
  favourite (favcache.json, db_mode 0): no third-party servers. The
  INTERNET tab is never opened. (Before v0.19.0 the favourite stayed
  empty: the server did not announce g_oss, fixed in vanguard#146.)

Usage:  clip_menus.py [--lang en|de] [--no-setup]  -> prints the AVI part(s)
"""
import argparse
import json
import os
import re
import sys
import time
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import etrig  # noqa: E402
import live  # noqa: E402

# live capture: 720p like clip_hns (the software renderer cannot hold
# 30 fps at 1080p once the map is drawn behind the ESC menu)
etrig.CONFIG['WIDTH'] = int(os.environ.get('VGV_LIVE_WIDTH', '1280'))
etrig.CONFIG['HEIGHT'] = int(os.environ.get('VGV_LIVE_HEIGHT', '720'))

# In game the client renders slower than 30 fps: the server runs in slow
# motion (sv_cheats `timescale`, see clip_hns.py) so the forced 1/30 s
# client clock never falls behind it. The menu-only part is not affected
# (the menus render fast and nothing there depends on server time).
SLOW = float(os.environ.get('VGV_LIVE_TIMESCALE', '0.6'))   # see clip_hns.py

# The menus render slower than 30 fps in the software renderer, and the
# capture advances the client clock 1/30 s per frame: one real second is
# less than a second of clip (~0.7 s with mod v0.19.0, ~0.37 s with the
# heavier v0.17 hub). Menu waits are given in clip seconds and divided by it.
MENU_RATE = float(os.environ.get('VGV_MENU_RATE', '0.7'))

SETS = ['+set', 'vg_fun', '1', '+set', 'vg_mode', 'none', '+set', 'vg_fun_hns', '0',
        '+set', 'sv_hostname', '^1Vanguard^7Mod ^3FUN ^7| oasis test']


def hub_override():
    """zzz_videohub.pk3: the shipped server list with the FUN card's
    address replaced by the rig server."""
    src = None
    for f in os.listdir(etrig.cfg('MOD')):
        if f.endswith('.pk3'):
            src = os.path.join(etrig.cfg('MOD'), f)
    with zipfile.ZipFile(src) as z:
        text = z.read('ui/vg_official_servers.txt').decode('utf-8')
    # first server block = FUN card
    # (anchored to an indented line: the file's header comment quotes
    # an 'address "host:port"' example too)
    text = re.sub(r'(?m)^(\s+address\s+")[^"]*(")', r'\g<1>127.0.0.1:%d\g<2>' % etrig.cfg('PORT'),
                  text, count=1)
    dst = os.path.join(etrig.cfg('CLIHOME'), 'vanguard', 'zzz_videohub.pk3')
    with zipfile.ZipFile(dst, 'w') as z:
        z.writestr('ui/vg_official_servers.txt', text)


def favourites():
    prof = os.path.join(etrig.cfg('CLIHOME'), 'vanguard', 'profiles', etrig.cfg('NAME'))
    os.makedirs(prof, exist_ok=True)
    with open(os.path.join(prof, 'favcache.json'), 'w') as f:
        json.dump([{'address': '127.0.0.1:%d' % etrig.cfg('PORT'),
                    'name': 'VanguardMod FUN | oasis test'}], f)


def setup():
    etrig.server_up('oasis', SETS)
    time.sleep(3)
    etrig.rcon('bot maxbots 8')
    etrig.rcon('timescale %g' % SLOW)


# The letter keys of the buttons the clip presses, per language (the
# underlined letter = the "^_" in the translated text; German since mod
# v0.19.0 / vanguard#146: SPIELEN = S, LISTE AKTUALISIEREN = A,
# ABSTIMMEN = A, SERVER-INFO = S).
KEYS = {
    'en': {'play': 'a', 'refresh': 'r', 'vote': 'v', 'serverinfo': 's'},
    # 'vote': None - in German the in-game rail's ABSTIMMEN (^_A) loses
    # its letter to the hidden ADMIN button below it ("^_ADMIN" has no
    # German text, and the later button with the same letter wins even
    # when hidden; found for this clip, mod v0.19.0). So the German clip
    # goes straight to SERVER-INFO.
    'de': {'play': 's', 'refresh': 'a', 'vote': None, 'serverinfo': 's'},
}


def park_cursor():
    """Move the menu cursor to the bottom-right corner, where its arrow
    lies outside the screen (the ui clamps the TIP to the screen, and the
    arrow points down-right from it). Relative motion only, no click; the
    corner holds no button (only the ESC / ENTER hints)."""
    for _ in range(4):
        etrig.mouse_rel(800, 600)
        time.sleep(0.15)


def record(lang='en'):
    k = KEYS[lang]
    etrig.stop('client')
    etrig.xvfb_up()
    extra = live.client_args() + ['+set', 'db_mode', '0', '+set', 'ui_netSource', '2']
    # client_argv() refreshes the client homepath and deletes every pk3
    # there: the test hub list and the favourites go in AFTER it
    argv = etrig.client_argv(lang, extra)
    hub_override()
    favourites()
    # etrig.start() begins a new client.log: parts are searched from 0
    etrig.start('client', argv, 'client.log', env=etrig.client_env())
    etrig.wait_log(etrig.client_log(), r'Initializing vanguard ui', 90)
    time.sleep(1.5)
    park_cursor()          # the cursor starts top-left, over the logo

    def menu(t):
        # waits in the menus are in CLIP seconds (see MENU_RATE)
        time.sleep(t / MENU_RATE)

    menu(4.5)              # hub: the cards query the servers, then hold
    etrig.key(k['play'])   # PLAY -> server browser, FAVORITES tab
    # (no REFRESH LIST: since v0.19.0 the start-up refresh lists the
    # favourite, and a refresh shows "Check your filters - no servers
    # found!" while it runs; k['refresh'] stays for older builds)
    menu(4.5)              # the list with the rig server (only favourite)
    etrig.key('Escape')    # back to the hub
    menu(1.5)
    etrig.key('1')         # JOIN the FUN card
    # Connecting ends the engine's capture by itself ("Wrote ..." for
    # part 1); it is started again in game, so the clip cuts from the hub
    # straight into the game (the loading screen is skipped).
    if not etrig.wait_log(etrig.client_log(), r'CL_InitCGame', 60):
        # the capture runs from the first frame and `stopvideo` needs the
        # in-game F9 bind: a client stuck in the menus would fill the disk
        etrig.stop('client')
        sys.exit('clip_menus: key 1 did not join the server (no CL_InitCGame)')
    time.sleep(3)          # the first snapshots, the map is drawn

    def wait(t):
        # waits in game are in GAME seconds (see SLOW)
        time.sleep(t / SLOW)

    live.start()           # part 2: in game
    wait(1.5)              # in game (spectator view)
    etrig.key('Escape')    # ESC menu overview
    time.sleep(0.3)        # the menu must be open, or it resets the cursor
    park_cursor()          # the in-game menu cursor starts top-left too
    wait(3.0)
    if k['vote']:
        etrig.key(k['vote'])   # VOTE: the MISC / MAPS / PLAYERS cards
        wait(4)
    etrig.key(k['serverinfo'])  # SERVER INFO
    wait(3)
    etrig.key('Escape')    # SERVER INFO -> back to the ESC menu
    wait(1)
    etrig.key('Escape')    # ESC menu closed
    wait(1)
    # the menu is closed again here: the F9 bind works
    live.stop()
    time.sleep(3)
    etrig.rcon('timescale 1', 0.05)
    for p in live.parts(0):
        print(p)


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('--lang', default='en', choices=sorted(KEYS))
    p.add_argument('--no-setup', action='store_true')
    a = p.parse_args(argv)
    if not a.no_setup:
        setup()
    record(a.lang)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
