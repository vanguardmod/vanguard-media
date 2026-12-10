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
"""clip_zombieround - bot-only Zombie rounds recorded as a DEMO.

Footage for the Zombie gameplay video (trailer_music.py, cut "zombie"):
whole rounds of `vg_mode zombie` seen from the outside - the countdown
("Everybody is human: spread out ..."), patient zero turning green, the
zombies chasing, knife infections, the humans shooting back, the "LAST
HUMAN" alert and both round banners ("THE ZOMBIES WIN THE ROUND", "THE
HUMANS SURVIVE").

Why a demo (like clip_hnsround.py): render.py replays it frame-exact at
1920x1080 / 30 fps. Everything Zombie draws comes from the configstring
CS_VG_FUN ("vgm" + "vgz", cg_vg_zombie.c), so the HUD line, the tint, the
last-human line and the banners show in demo playback as they do live;
the "LAST HUMAN" centre print goes to every client, the spectator too.
Not in the demo: patient zero's own "You are PATIENT ZERO" print (sent to
that client only) - the video's caption says it instead.

The players are Omni-bots only; VGTester is a spectator and the recipe
picks whom he follows, from `vg_funtest show all` (team, health and
position per slot; devmap cheats) and the VG_Zombie lines in games.log:

- countdown: a human, a new one every --follow seconds (everybody is
  human and spreads out);
- round: by default the zombie closest to a living human (a chase, a
  knife hit, an infection is what the video needs); every --swap
  seconds for a few seconds the human closest to a zombie instead, so
  the footage also has humans shooting at the green zombies;
- last human: the zombie closest to him (he is the subject of the alert);
- after "round=N end": nobody new, the banner stays for _endtime s.

Bots as zombies are weak (a knife, Omni-bot's normal goals), so a take
uses several patient zeros (--first, `vg_mode_zombie_first`) and many
bots; --damage / --humanweapon tune how fast a round turns.

Usage:  clip_zombieround.py [--map oasis] [--name vg-zombie-oasis]
                            [--first 3] [--roundtime 90] [--rounds 2]
                            [--damage 35] [--humanweapon class]
                            [--bots 14] [--no-setup]
        then: render.py <name> --stream --set cg_drawSpectatorNames 0 --encode ...
"""
import argparse
import math
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import etrig  # noqa: E402

# zombie team in these takes: 1 = Axis (the mode's default), so the
# humans are the Allies
ZTEAM = 1


def settings(a):
    # every Zombie cvar the take relies on is set explicitly: the mode's
    # cvars are archived in the server homepath, an old take's value
    # would otherwise leak in (and the other modes / fun features stay
    # off, so nothing else shows up on screen)
    return ['+set', 'vg_fun', '1', '+set', 'vg_mode', 'zombie',
            '+set', 'vg_fun_hns', '0',
            '+set', 'vg_fun_tripmines', '0',
            '+set', 'vg_mode_zombie_first', str(a.first),
            '+set', 'vg_mode_zombie_firstpct', '0',
            '+set', 'vg_mode_zombie_team', str(ZTEAM),
            '+set', 'vg_mode_zombie_health', '250',
            '+set', 'vg_mode_zombie_speed', '125',
            '+set', 'vg_mode_zombie_jump', '130',
            '+set', 'vg_mode_zombie_damage', str(a.damage),
            '+set', 'vg_mode_zombie_respawn', '3',
            '+set', 'vg_mode_zombie_infectdelay', '2',
            '+set', 'vg_mode_zombie_roundtime', str(a.roundtime),
            # rounds 0: the map never ends by the round count while the
            # take runs; the recipe stops after --rounds itself
            '+set', 'vg_mode_zombie_rounds', '0',
            '+set', 'vg_mode_zombie_preptime', str(a.prep),
            # a longer banner than the default 6 s: the video cuts it on
            # a downbeat and needs some footage before and after
            '+set', 'vg_mode_zombie_endtime', '8',
            '+set', 'vg_mode_zombie_minplayers', '2',
            '+set', 'vg_mode_zombie_tint', '1',
            '+set', 'vg_mode_zombie_humanweapon', a.humanweapon,
            '+set', 'g_teamForceBalance', '0']


def sets(a):
    """The settings as ONE '+exec' of a cfg in the server homepath.

    Why not '+set' words like clip_hnsround.py: the engine keeps at most
    32 console lines from the command line (each '+...' is one); with
    etrig's own dozen and these twenty-odd the '+devmap' at the end was
    dropped and the server idled without a map."""
    w = settings(a)
    lines = ['set %s "%s"' % (w[i + 1], w[i + 2]) for i in range(0, len(w), 3)]
    d = os.path.join(etrig.cfg('SRVHOME'), 'vanguard')
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'vgzombie.cfg'), 'w').write('\n'.join(lines) + '\n')
    return ['+exec', 'vgzombie.cfg']


def setup(a):
    # Omni-bot writes "bot balanceteams" into its cfg at once; a killed
    # earlier take can have left 0 there (the mode restores it only on a
    # clean stop). Reset the rig copy's line so every take starts alike.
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
    # bot addbot <team 1=Axis 2=Allies> <class 0..4>: the mode moves
    # everybody to the human team at the countdown anyway; the class
    # decides the humans' loadout (soldiers bring Panzerfaust / MG,
    # medics revive, engineers and field ops add grenades and airstrikes)
    classes = (0, 1, 2, 3, 4, 0, 1)
    for k in range(a.bots):
        etrig.rcon('bot addbot %d %d' % (1 + k % 2, classes[(k // 2) % len(classes)]))
        time.sleep(0.3)
    etrig.client_up('en')
    time.sleep(8)
    etrig.cmd('team s')
    if not etrig.wait_log(etrig.games_log(), r'VG_Zombie: (begin|round=\d+ start)', 120, at):
        print('Zombie did not begin (see games.log)')


def _dist(p, q):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(p, q)))


def record(a):
    gl = etrig.games_log()
    at = etrig.log_size(gl)
    etrig.cmd('record %s' % a.name)
    time.sleep(0.5)
    # a fresh round, so the demo starts with the full countdown
    etrig.rcon('!mode restart')
    phase = 'prep'
    target = -1
    last = 0.0
    swap_at = time.time() + a.swap
    ended_at = None
    rounds_done = 0
    t0 = time.time()
    while time.time() - t0 < a.max:
        time.sleep(0.5)
        with open(gl, errors='replace') as f:
            f.seek(at)
            text = f.read()
        ev = re.findall(r'VG_Zombie: round=(\d+) (start|lasthuman client=(\d+)|end winner=(\w+))', text)
        # rounds that really ended (an aborted round has winner=none)
        done = sorted({int(e[0]) for e in ev if e[3] and e[3] != 'none'})
        if len(done) > rounds_done:
            rounds_done = len(done)
            ended_at = time.time()
        # the last wanted round ended: keep the banner (endtime 8 s)
        if rounds_done >= a.rounds and time.time() - ended_at > 9.0:
            break
        lasthuman = -1
        if ev:
            e = ev[-1]
            if e[1] == 'start':
                if phase != 'play':
                    phase, last = 'play', 0.0
            elif e[1].startswith('lasthuman'):
                phase, lasthuman = 'play', int(e[2])
            else:
                # after the banner the next countdown begins
                phase = 'end' if time.time() - (ended_at or 0) < 8.5 else 'prep'
        if phase == 'end':
            continue
        sl = etrig.slots()
        live = {n: s for n, s in sl.items() if s['team'] in (1, 2) and s['health'] > 0 and not s['limbo']}
        if phase == 'prep':
            if live and (time.time() - last > a.follow or target not in live):
                later = [n for n in sorted(live) if n > target]
                target = (later or sorted(live))[0]
                etrig.cmd('follow %d' % target)
                last = time.time()
            continue
        zombies = [n for n, s in live.items() if s['team'] == ZTEAM]
        humans = [n for n, s in live.items() if s['team'] != ZTEAM]
        if not zombies or not humans:
            continue
        # a short human stint every --swap seconds (humans shooting)
        want_human = a.swap > 0 and swap_at <= time.time() < swap_at + a.human_for
        if time.time() >= swap_at + a.human_for:
            swap_at = time.time() + a.swap
        if lasthuman in humans:
            # the last human: the zombie hunting him
            pool, prey = zombies, [lasthuman]
        elif want_human:
            pool, prey = humans, zombies
        else:
            pool, prey = zombies, humans
        best, bd = None, 1e9
        for s in pool:
            d = min(_dist(live[s]['pos'], live[h]['pos']) for h in prey)
            if d < bd:
                best, bd = s, d
        cur = None
        if target in pool:
            cur = min(_dist(live[target]['pos'], live[h]['pos']) for h in prey)
        # hysteresis like clip_hnsround.py: keep the current one unless
        # another is clearly closer, never switch more often than every 3 s
        if target not in pool or (cur - bd > 400 and time.time() - last > 3.0):
            if best != target:
                target = best
                etrig.cmd('follow %d' % target)
                last = time.time()
    etrig.cmd('stoprecord')
    print('recorded %s: %.0f s, rounds ended %d' % (a.name, time.time() - t0, rounds_done))


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('--map', default='oasis', help='a stock map with an Omni-bot nav (oasis, goldrush, radar, ...)')
    p.add_argument('--name', default='vg-zombie')
    p.add_argument('--first', type=int, default=3, help='vg_mode_zombie_first (patient zeros)')
    p.add_argument('--roundtime', type=int, default=90, help='vg_mode_zombie_roundtime (s)')
    p.add_argument('--prep', type=int, default=10, help='vg_mode_zombie_preptime (s)')
    p.add_argument('--damage', type=int, default=35, help='vg_mode_zombie_damage')
    p.add_argument('--humanweapon', default='class', help='vg_mode_zombie_humanweapon')
    p.add_argument('--bots', type=int, default=14)
    p.add_argument('--rounds', type=int, default=2, help='rounds per demo')
    p.add_argument('--follow', type=float, default=4.0, help='countdown: seconds per followed human')
    p.add_argument('--swap', type=float, default=14.0, help='round: seconds between human stints (0 = never)')
    p.add_argument('--human-for', type=float, default=5.0, help='length of a human stint (s)')
    p.add_argument('--max', type=float, default=300.0, help='longest recording (s)')
    p.add_argument('--no-setup', action='store_true', help='reuse the running rig')
    a = p.parse_args(argv)
    if not a.no_setup:
        setup(a)
    record(a)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
