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
"""clip_chat - LIVE capture of the redesigned in-game chat (EN or DE).

What the clip shows: VGTester stands on oasis while bots and he chat on
all three channels - ALL, TEAM and FIRETEAM. First the play-time look
(cg_vgChatStyle 2 = B, the default), then VGTester opens the team chat
and types: the typing view (cg_vgChatStyleTyping 3 = C, the window with
its channel tabs). At the end the play-time look is switched through
A (1), B (2) and C (3) - off camera, through the F9 cfg, so no console
is ever on screen.

How, and why so:
- Live, not a demo: the typing view belongs to the local player's
  message field, which a demo does not contain.
- The bots talk on cue through a command of the RIG's omni-bot copy
  (`/bot vgsay <name> <cmd> <text>`, VGSAY_GM below, appended to its
  global_scripts/commands.gm by install_vgsay() - not part of omni-bot
  or the mod): the bot runs say / say_team / say_buddy like a player.
- Fireteam: VGTester creates one and invites a bot, which accepts it
  through vgsay (`fireteam apply ...` is a normal client command).
- 720p and the server in slow motion like clip_hns.py (the software
  renderer manages ~12 fps live).
- The chat lines are invented short game talk, ASCII only (Xvfb's keymap
  has no umlauts); the channel badges and hints come from the mod and
  are translated by it.

Usage:  clip_chat.py [--lang en|de] [--no-setup]  -> prints the AVI part(s)
"""
import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import etrig  # noqa: E402
import live  # noqa: E402

etrig.CONFIG['WIDTH'] = int(os.environ.get('VGV_LIVE_WIDTH', '1280'))
etrig.CONFIG['HEIGHT'] = int(os.environ.get('VGV_LIVE_HEIGHT', '720'))
SLOW = float(os.environ.get('VGV_LIVE_TIMESCALE', '0.4'))

# a calm corner of the Allied side of oasis, looking down the street
SPOT = (3790, 7290, -431, 178)

SETS = ['+set', 'vg_fun', '1', '+set', 'vg_mode', 'none', '+set', 'vg_fun_hns', '0',
        '+set', 'vg_fun_instantspawn', '1', '+set', 'g_teamForceBalance', '0']

# (who, client command, text): who = a bot name part or 'me' (VGTester
# types it in the open chat field). EN and DE texts.
LINES = {
    'en': {
        'b1': [('Thor', 'say', 'gl hf'), ('Wens', 'say_team', 'Engineer here, I take the wall'),
               ('Morgan', 'say_buddy', 'Fireteam: on me')],
        'me': ('messagemode2', 'Going left, cover me'),
        'b2': [('Wens', 'say_team', 'On my way'), ('Halfwit', 'say', 'nice one')],
        # one fresh line per look A / B / C, so each look shows a new message
        'cyc': [('Thor', 'say', 'push the wall'), ('Morgan', 'say_buddy', 'I have ammo'),
                ('Wens', 'say_team', 'Dynamite planted')],
    },
    'de': {
        'b1': [('Thor', 'say', 'viel Erfolg'), ('Wens', 'say_team', 'Pionier hier, ich nehme die Mauer'),
               ('Morgan', 'say_buddy', 'Fireteam: zu mir')],
        'me': ('messagemode2', 'Ich gehe links, gebt Deckung'),
        'b2': [('Wens', 'say_team', 'Bin unterwegs'), ('Halfwit', 'say', 'gut gemacht')],
        'cyc': [('Thor', 'say', 'alle zur Mauer'), ('Morgan', 'say_buddy', 'hab Munition'),
                ('Wens', 'say_team', 'Dynamit liegt')],
    },
}


# The omni-bot command the bots talk with. Appended once to the RIG's
# omni-bot copy (etrig CONFIG OMNIBOT), never to a shipped omni-bot.
VGSAY_GM = r"""///////////////////////////////////////////////////////////////////////////////
// VanguardMod video rig only (this omni-bot copy, not shipped): make a bot
// type a chat line on cue, for the chat clip. /bot vgsay <name part> <cmd> <text...>
// <cmd> is the client command the bot runs: say, say_team, say_buddy,
// or any other (e.g. "fireteam") - the rest of the words follow it.
Commands["vgsay"] =
{
	Func = function(_params)
	{
		if ( tableCount(_params) < 2 ) { print("usage: /bot vgsay <name part> <cmd> <text...>"); return; }
		text = "";
		for ( i = 2; i < tableCount(_params); i += 1 )
		{
			text = text + " " + ToString(_params[ i ]);
		}
		foreach ( bot in BotTable )
		{
			if ( bot.Name.Find(ToString(_params[ 0 ])) >= 0 )
			{
				bot.ExecCommand( ToString(_params[ 1 ]) + text );
				print("vgsay:", bot.Name, ToString(_params[ 1 ]), text);
				return;
			}
		}
		print("vgsay: no bot matches", _params[ 0 ]);
	},
	Help = { "Video rig: a bot runs a chat command", "Usage: /bot vgsay <name part> <cmd> <text...>" },
};
"""


def install_vgsay():
    """Add /bot vgsay to the rig's omni-bot copy (once)."""
    path = os.path.join(etrig.cfg('OMNIBOT'), 'global_scripts', 'commands.gm')
    text = open(path).read()
    if 'Commands["vgsay"]' not in text:
        with open(path, 'a') as f:
            f.write('\n' + VGSAY_GM)


def bot(name, command, text=''):
    etrig.rcon('bot vgsay %s %s %s' % (name, command, text), 0.3)


def setup(lang):
    install_vgsay()      # before the server loads omni-bot
    etrig.server_up('oasis', SETS)
    time.sleep(3)
    etrig.rcon('bot maxbots -1')
    etrig.rcon('bot kickall')
    etrig.rcon('bot balanceteams 0')
    etrig.client_up(lang)
    time.sleep(8)
    etrig.cmd('team b 1')
    time.sleep(2)
    # named bots, so the lines above find them. All Allied: with no enemy
    # nobody fights around VGTester and no objective messages come.
    # omni-bot: /bot addbot <team 1 = Axis, 2 = Allies> <class> <name>
    for name, team, cls in (('Wens', 2, 3), ('Morgan', 2, 2), ('Thor', 2, 1), ('Halfwit', 2, 4)):
        etrig.rcon('bot addbot %d %d %s' % (team, cls, name), 1.0)
        time.sleep(1.5)


def record(lang):
    L = LINES[lang]

    def wait(t):
        time.sleep(t / SLOW)

    etrig.ensure_flag('god', 'godmode')
    etrig.ensure_flag('notarget', 'notarget')
    etrig.rcon('vg_funtest tp 0 %d %d %d %d' % SPOT, 0.05)
    # fireteam: VGTester creates it, Morgan joins (both Allied)
    etrig.cmd('fireteam create')
    time.sleep(1)
    bot('Morgan', 'fireteam', 'apply 1')
    time.sleep(1)
    etrig.cmd('fireteam invite Morgan')
    time.sleep(1)
    bot('Morgan', 'fireteam', 'accept')
    # the chat HUD (chat shown, popups hidden, see etrig.VIDEO_HUD) and
    # the chat's fade time back to normal (the clean clip settings set
    # cg_teamChatTime 0 so no chat shows in the other clips)
    etrig.cmd('cg_altHud vgvideochat; cg_teamChatTime 8000; cg_vgChatStyle 2; clear')
    time.sleep(6)            # old popups (joined team, fireteam) fade
    etrig.rcon('timescale %g' % SLOW, 0.05)
    cat = etrig.log_size(etrig.client_log())
    live.start()
    wait(1.5)
    for name, c, text in L['b1']:          # style B while playing
        bot(name, c, text)
        wait(1.6)
    wait(0.8)
    mode, text = L['me']
    etrig.cmd(mode)                        # open the team chat: view C
    wait(1.2)
    etrig.type_text(text, int(90 / SLOW))
    wait(1.0)
    etrig.key('Return')
    wait(1.2)
    for name, c, text in L['b2']:
        bot(name, c, text)
        wait(1.4)
    for style, (name, c, text) in zip((1, 2, 3), L['cyc']):   # A, B, C - off camera
        etrig.cmd('cg_vgChatStyle %d' % style)
        wait(0.4)
        bot(name, c, text)
        wait(2.6)
    etrig.cmd('cg_vgChatStyle 2')
    wait(0.5)
    live.stop()
    etrig.rcon('timescale 1', 0.05)
    time.sleep(3)
    for p in live.parts(cat):
        print(p)


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('--lang', default='en', choices=sorted(LINES))
    p.add_argument('--no-setup', action='store_true')
    a = p.parse_args(argv)
    if not a.no_setup:
        setup(a.lang)
    record(a.lang)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
