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
"""clip_gungameround - bot-only Gun Game rounds recorded as a DEMO.

Footage for the Gun Game gameplay video (trailer_music.py, cut
"gungame"): whole rounds of `vg_mode gungame` seen over the shoulder of
the bot who leads the race - the round countdown, the weapon in his
hands changing after every kill, the HUD line "Step 5/10  FG42  next:
MG42     Leader: <name> 5/10" counting up, multikill announcements,
"<name> is on the LAST STEP: Knife!" for everybody, the knife hunt and
the round banner "<NAME> WINS THE ROUND".

Why a demo (like clip_zombieround.py): render.py replays it frame-exact
at 1920x1080 / 30 fps. Everything Gun Game draws for a spectator comes
from the configstring CS_VG_FUN ("vgm" + "vgg", cg_vg_gungame.c): the
HUD line shows the FOLLOWED player's step, so following the leader turns
the line into the ladder progression. Not in the demo: the step-up
popup "Gun Game: step N of M" (sent to that player only) - the video's
captions say it instead.

The players are Omni-bots only; VGTester is a spectator and the recipe
picks whom he follows, from the VG_GunGame lines in games.log (every
step change is logged with client and new step) and `vg_funtest show
all` (devmap cheats; who is alive):

- countdown: a new bot every --follow seconds (everybody on step 1);
- race: the leader (highest step; on a tie the one who got there
  first stays). A new leader takes over only when he is a whole step
  ahead of the followed bot and the camera has held for --hold seconds,
  so the picture does not flicker between two bots racing neck and neck;
  every --swap seconds a short stint (--other-for s) on another bot who
  just stepped up, so the footage has more than one fighter;
- last step: the bot on the knife step, for good (his hunt and his win);
  Omni-bots with only a knife hardly ever land a stab, so after
  --knife-assist seconds the recipe helps him to the last kill (see
  knife_assist(); the video cuts at the teleport);
- after "round=N end": nobody new, the banner stays for _endtime s.

Multikills: the fun feature vg_fun_sprees (bitmask 2 = multikills, 1 =
killing sprees) prints "DOUBLE KILL" / "MULTI KILL" lines for everybody;
with --sprees-print 1 they are centre prints like the last-step line.
An explosive middle of the ladder (MG, Panzerfaust, flamethrower, rifle
grenade) gives the multikills.

Usage:  clip_gungameround.py [--map oasis] [--name vg-gg-oasis]
                             [--ladder "thompson mp40 ..."] [--rounds 1]
                             [--bots 12] [--no-setup]
        then: render.py <name> --stream --set cg_drawSpectatorNames 0
"""
import argparse
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import etrig  # noqa: E402

# Ten steps that look different on screen: three SMGs, the FG42, the
# MG, then the explosive middle (multikills), the akimbo pistols and the
# knife as the last step (the knife hunt is the finale). With 12 bots one
# of them gets through in about three to four minutes.
LADDER = 'thompson mp40 sten fg42 mg panzer flamer riflenade akimbo knife'


def settings(a):
    # every Gun Game cvar the take relies on is set explicitly: the
    # mode's cvars are archived in the server homepath, an old take's
    # value would otherwise leak in; the other modes / fun features stay
    # off, so nothing else shows up on screen
    return ['+set', 'vg_fun', '1', '+set', 'vg_mode', 'gungame',
            '+set', 'vg_fun_hns', '0',
            '+set', 'vg_fun_tripmines', '0',
            '+set', 'vg_mode_gungame_ladder', a.ladder,
            '+set', 'vg_mode_gungame_killsperstep', '1',
            '+set', 'vg_mode_gungame_knifesteal', '1',
            # no demotion: a bot that blows himself up with the
            # Panzerfaust would go back a step, the race would drag
            '+set', 'vg_mode_gungame_suicidedemote', '0',
            '+set', 'vg_mode_gungame_spawnprotect', '2',
            '+set', 'vg_mode_gungame_refill', '1',
            '+set', 'vg_mode_gungame_ammoregen', '3',
            '+set', 'vg_mode_gungame_freecharge', '1',
            '+set', 'vg_mode_gungame_classtools', '0',
            '+set', 'vg_mode_gungame_teamwin', '1',
            # rounds 0: the map never ends by the round count while the
            # take runs; the recipe stops after --rounds itself
            '+set', 'vg_mode_gungame_rounds', '0',
            '+set', 'vg_mode_gungame_respawn', '2',
            '+set', 'vg_mode_gungame_preptime', str(a.prep),
            # a longer banner than the default 6 s: the video cuts it on
            # a downbeat and needs some footage before and after
            '+set', 'vg_mode_gungame_endtime', '8',
            '+set', 'vg_mode_gungame_minplayers', '2',
            # multikill (2) + killing spree (1) announcements
            '+set', 'vg_fun_sprees', str(a.sprees),
            '+set', 'vg_fun_sprees_print', str(a.sprees_print),
            '+set', 'vg_fun_sprees_multikill_ms', '3000',
            '+set', 'g_teamForceBalance', '0']


def sets(a):
    """The settings as ONE '+exec' of a cfg in the server homepath (the
    engine keeps at most 32 '+' commands from the command line, see
    clip_zombieround.py)."""
    w = settings(a)
    lines = ['set %s "%s"' % (w[i + 1], w[i + 2]) for i in range(0, len(w), 3)]
    d = os.path.join(etrig.cfg('SRVHOME'), 'vanguard')
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, 'vggungame.cfg'), 'w').write('\n'.join(lines) + '\n')
    return ['+exec', 'vggungame.cfg']


def setup(a):
    # a killed earlier take can leave "BalanceTeams = 0" in the rig's
    # omni-bot.cfg (see clip_zombieround.py): reset it, teams stay even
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
    # bot addbot <team 1=Axis 2=Allies> <class 0..4>: a mixed squad per
    # side (the class only decides the spawn kit and the model; Gun Game
    # hands out the ladder weapon)
    classes = (0, 1, 2, 3, 4, 0, 1, 2)
    for k in range(a.bots):
        etrig.rcon('bot addbot %d %d' % (1 + k % 2, classes[(k // 2) % len(classes)]))
        time.sleep(0.3)
    etrig.client_up('en')
    time.sleep(8)
    etrig.cmd('team s')
    # wait for the first round's START, not just "begin": a "!mode
    # restart" sent during the first countdown was ignored (fueldump
    # take: the demo began mid-round without its countdown)
    if not etrig.wait_log(etrig.games_log(), r'VG_GunGame: round=\d+ start', 120, at):
        print('Gun Game did not begin (see games.log)')
    time.sleep(2)


def knife_assist(k):
    """Help the bot on the knife step to his last kill.

    Why: Omni-bots with only a knife hardly ever land a stab (first
    takes: four bots on the knife step for 200 s, not one knife kill), so
    a round would never end on its own. The recipe puts the nearest living
    enemy right in front of him, both facing the same way (his back to
    the knife), and gives the bot 1.5 s for a real stab; if he does not
    stab, `vg_funtest hurt <victim> <bot> 1000 5` deals the kill as a
    knife kill (MOD_KNIFE = 5) by that bot - the same code path a real
    stab takes, so Gun Game ends the round as it would. The teleport is
    a jump in the followed bot's view: the video cuts there."""
    sl = etrig.slots()
    me = sl.get(k)
    if not me or me['health'] <= 0 or me['limbo'] or me['team'] not in (1, 2):
        return
    foes = [n for n, s in sl.items() if s['team'] in (1, 2) and s['team'] != me['team']
            and s['health'] > 0 and not s['limbo']]
    if not foes:
        return
    v = min(foes, key=lambda n: sum((x - y) ** 2 for x, y in zip(sl[n]['pos'], me['pos'])))
    x, y, z = me['pos']
    etrig.rcon('vg_funtest tp %d %d %d %d 0' % (k, x, y, z), 0.05)
    etrig.rcon('vg_funtest tp %d %d %d %d 0' % (v, x + 56, y, z), 0.05)
    time.sleep(1.5)
    st = etrig.slots().get(v)
    if st and st['health'] > 0:
        etrig.rcon('vg_funtest hurt %d %d 1000 5' % (v, k), 0.05)
    print('knife assist: bot %d, victim %d' % (k, v))


def record(a):
    gl = etrig.games_log()
    at = etrig.log_size(gl)
    etrig.cmd('record %s' % a.name)
    time.sleep(0.5)
    # a fresh round, so the demo starts with the countdown and everybody
    # on step 1
    etrig.rcon('!mode restart')
    target = -1
    last = 0.0
    swap_at = time.time() + a.swap
    other_until = 0.0
    rounds_done = 0
    ended_at = None
    knife_since = {}                        # round start offset -> time the last step began
    assisted = 0.0
    t0 = time.time()
    while time.time() - t0 < a.max:
        time.sleep(0.5)
        with open(gl, errors='replace') as f:
            f.seek(at)
            text = f.read()
        # the current round only: everything after its last "start"
        starts = [m.end() for m in re.finditer(r'VG_GunGame: round=\d+ start', text)]
        cur = text[starts[-1]:] if starts else ''
        done = len(re.findall(r'VG_GunGame: round=\d+ end winner=\d+', text))
        if done > rounds_done:
            rounds_done = done
            ended_at = time.time()
        if rounds_done >= a.rounds and time.time() - ended_at > 9.0:
            break
        if ended_at and time.time() - ended_at < 8.5:
            continue                        # the banner: keep the camera
        if not starts or (ended_at and len(starts) <= rounds_done):
            # countdown (before the first start, or the next round's
            # countdown after a banner): a new bot every --follow s
            if time.time() - last > a.follow:
                etrig.cmd('follownext')
                last = time.time()
            continue
        # steps in this round, in log order: (client, new step); the
        # order also breaks ties (the earlier one leads)
        step = {}
        order = []
        for m in re.finditer(r'step client=(\d+) from=\d+ to=(\d+)', cur):
            c, s = int(m.group(1)), int(m.group(2))
            step[c] = s
            order.append(c)
        lastc = re.findall(r'laststep client=(\d+)', cur)
        now = time.time()
        if lastc:
            want = int(lastc[0])            # the knife step: stay on him
            key = starts[-1]
            knife_since.setdefault(key, now)
            if (a.knife_assist > 0 and target == want and now - knife_since[key] > a.knife_assist
                    and now - assisted > 6.0):
                knife_assist(want)
                assisted = time.time()
        elif step:
            if now < other_until:
                want = target               # a stint on another bot runs
            elif a.swap > 0 and now >= swap_at and [c for c in order if c != target]:
                # a short stint on the bot who stepped up last (not the
                # followed one): more fighters, more weapons on screen
                want = [c for c in reversed(order) if c != target][0]
                other_until = now + a.other_for
                swap_at = now + a.swap
            else:
                top = max(step.values())
                # the leader; on a tie the one who got there first
                want = [c for c in order if step[c] == top][0]
                # hysteresis: keep the followed bot unless the leader is a
                # whole step ahead AND the camera held for --hold seconds
                if target in step and (step[want] - step[target] < 1 or now - last < a.hold):
                    want = target
        else:
            if now - last > a.follow:
                etrig.cmd('follownext')
                last = now
            continue
        if want != target and (now - last > 2.0 or lastc):
            target = want
            etrig.cmd('follow %d' % target)
            last = now
    etrig.cmd('stoprecord')
    print('recorded %s: %.0f s, rounds ended %d' % (a.name, time.time() - t0, rounds_done))


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('--map', default='oasis', help='a stock map with an Omni-bot nav (oasis, goldrush, radar, ...)')
    p.add_argument('--name', default='vg-gg')
    p.add_argument('--ladder', default=LADDER, help='vg_mode_gungame_ladder')
    p.add_argument('--prep', type=int, default=5, help='vg_mode_gungame_preptime (s)')
    p.add_argument('--sprees', type=int, default=3, help='vg_fun_sprees bitmask (1 sprees, 2 multikills)')
    p.add_argument('--sprees-print', type=int, default=1, help='vg_fun_sprees_print (0 popup, 1 centre)')
    p.add_argument('--bots', type=int, default=12)
    p.add_argument('--rounds', type=int, default=1, help='rounds per demo')
    p.add_argument('--follow', type=float, default=3.0, help='countdown: seconds per followed bot')
    p.add_argument('--hold', type=float, default=6.0, help='race: shortest time on one bot before a new leader takes over')
    p.add_argument('--swap', type=float, default=25.0, help='race: seconds between stints on another bot (0 = never)')
    p.add_argument('--other-for', type=float, default=5.0, help='length of such a stint (s)')
    p.add_argument('--knife-assist', type=float, default=25.0,
                   help='seconds on the knife step before the recipe helps the bot to his last kill (0 = never)')
    p.add_argument('--max', type=float, default=420.0, help='longest recording (s)')
    p.add_argument('--no-setup', action='store_true', help='reuse the running rig')
    a = p.parse_args(argv)
    if not a.no_setup:
        setup(a)
    record(a)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
