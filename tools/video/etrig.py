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
"""etrig - a headless ET: Legacy recording rig (Xvfb + server + client).

Why this exists: every feature clip starts the same way - a virtual
display with OpenGL, a dedicated server with Omni-bots, a client called
VGTester that joins it - and every clip must be reproducible when the mod
changes. Before this module each media run had its own copy-pasted rig
script; this is the one shared version the clip recipes (clip_*.py) and
render.py import.

Everything is configured by environment variables (see CONFIG below and
README.md), so the same scripts run on any machine that has an ET: Legacy
engine build, the VanguardMod build and the stock pak0-2.pk3.

Safety rules baked in (they come from earlier rigs that broke things):

- Processes are stopped ONLY through the pidfiles this module wrote. The
  engine binaries all have the same names, so a kill by name would also
  hit other people's servers on the same machine.
- Client commands go through a cfg file plus a key bind (F9 runs
  "exec vgrig.cfg"), never by typing into the console: if the console is
  closed, typed letters reach the menus as hotkeys (x = quit).
- No mouse clicks are ever sent: the ET menu cursor follows relative
  motion only, a click lands wherever the real X pointer is.

Usage (also importable):
  etrig.py up [map] [+set name value ...]   Xvfb + server + client
  etrig.py client [--lang de] [extra args]  (re)start only the client
  etrig.py cmd "<client console commands>"  run commands in the client
  etrig.py rcon <command>                   server console via rcon
  etrig.py down [client|server|xvfb|all]
"""
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import time

# ---------------------------------------------------------------------
# Configuration. Defaults fit the layout of the VanguardMod dev box
# (below the home directory); override with the environment (VGV_*).
# Paths must be absolute.
# ---------------------------------------------------------------------
CONFIG = {
    # directory with etl.x86_64 and etlded.x86_64 (an ET: Legacy build)
    'ENGINE': os.environ.get('VGV_ENGINE', os.path.expanduser('~/projects/vanguardmod/vanguard-mod/build-server')),
    # the mod build output: build/vanguard with the *.so and the mod pk3
    'MOD': os.environ.get('VGV_MOD', os.path.expanduser('~/vg-work/video-build/vanguard')),
    # directory that holds the stock pak0.pk3 .. pak2.pk3
    'ETMAIN': os.environ.get('VGV_ETMAIN', os.path.expanduser('~/et-assets')),
    # an Omni-bot runtime directory (omnibot_et.x86_64.so, et/nav, ...)
    'OMNIBOT': os.environ.get('VGV_OMNIBOT', os.path.expanduser('~/vg-work/video-rig/omni-bot')),
    # an Xvfb binary that supports GLX (llvmpipe is fine)
    'XVFB': os.environ.get('VGV_XVFB', 'Xvfb'),
    # rig work directory: base paths, logs and pidfiles live here
    'WORK': os.environ.get('VGV_WORK', os.path.expanduser('~/vg-work/video-rig')),
    'DISPLAY': os.environ.get('VGV_DISPLAY', ':18'),
    'PORT': int(os.environ.get('VGV_PORT', '27977')),
    'CLIPORT': int(os.environ.get('VGV_CLIPORT', '27974')),
    'RCON': os.environ.get('VGV_RCON', 'vgvideo'),
    'WIDTH': int(os.environ.get('VGV_WIDTH', '1920')),
    'HEIGHT': int(os.environ.get('VGV_HEIGHT', '1080')),
    'SRVHOME': os.environ.get('VGV_SRVHOME', os.path.expanduser('~/.etlegacy-vanguard-video-srv')),
    'CLIHOME': os.environ.get('VGV_CLIHOME', os.path.expanduser('~/.etlegacy-vanguard-video-cli')),
    'NAME': os.environ.get('VGV_NAME', 'VGTester'),
}

# Server settings every clip shares. sv_pure 0: the client gets a COPY of
# the server's pk3 anyway (a symlink would be overwritten when the client
# extracts cgame/ui through it). The map is started with devmap so the
# test tools (setviewpos, god, vg_funtest) work.
SERVER_CFG = """set sv_hostname "VanguardMod video rig"
set sv_maxclients 16
set g_gametype 2
set sv_pure 0
set sv_lanForceRate 0
set sv_allowDownload 0
set g_warmup 0
set g_doWarmup 0
set timelimit 0
set g_teamForceBalance 0
set omnibot_enable 1
set bot_minplayers 0
set g_inactivity 0
set g_spectatorInactivity 0
set developer 1
set g_logSync 1
"""

# Client settings for clean frames. (cg_vgHideCamBind 1 stops cgame's
# one-time default bind; F5 -> vg_hidecam is bound here instead, so the
# hider cam has its real default key on a fresh profile too.) They are written to autoexec.cfg AND
# the profile config, because a fresh profile's default config runs
# unbindall after autoexec (the F9 bind would be lost).
# cg_draw2D / cg_drawSpectatorNames: render.py --set passes them for a
# clean pass, but both are archived cvars and the engine writes the
# profile's etconfig.cfg as soon as one changes - a later LIVE take then
# had no HUD at all (no Hide 'n Seek status line, no visibility meter).
# So every client start puts them back. Spectator names stay off: in a
# spectator demo cgame draws a big name tag over every player.
CLIENT_CLEAN = """bind F9 "exec vgrig.cfg"
seta cg_drawFPS 0
seta cg_lagometer 0
seta cg_drawSnapshot 0
seta con_notifytime 0
seta cg_teamChatTime 0
seta cg_voiceChats 0
seta cg_voiceText 0
seta cg_drawEnvAwareness 0
seta cg_drawTeamOverlay 0
seta cg_drawDemoRecording 0
seta cg_autoAction 0
seta cl_autoupdate 0
seta cg_vgHideCamBind 1
bind F5 "vg_hidecam"
seta demo_infoWindow 0
seta demo_drawTimeScale 0
seta cg_altHud vgvideo
seta cg_draw2D 1
seta cg_drawSpectatorNames 0
"""

# A custom HUD "vgvideo" (ETL's HUD format, profiles/<name>/hud.dat):
# the stock ETmain HUD minus everything that is not part of a feature
# clip - the REPLAY marker of demo playback, spectator / limbo / follow
# hints, chat, vote text, FPS, ping, lagometer, clock. The kill feed and
# centre prints stay: they usually ARE the subject.
# Components hidden in every clip (demo/spectator overlays, net/debug
# meters). The chat is hidden too, except in the chat clip.
_HIDDEN = ('demotext', 'spectatortext', 'limbotext', 'followtext', 'spectatorstatus',
           'localtime', 'fps', 'snapshot', 'ping', 'speed', 'lagometer',
           'votetext', 'missilecamera')

VIDEO_HUD = {
    'version': 7,
    'huds': [{
        # the default clip HUD (cg_altHud vgvideo)
        'name': 'vgvideo',
        'parent': 'ETmain',
        'components': {c: {'visible': False} for c in _HIDDEN + ('chat',)},
    }, {
        # the chat clip's HUD (cg_altHud vgvideochat): the chat shown, but
        # the popup lines (obituaries, objective messages) hidden - they
        # sit where the chat is and the chat is the subject
        'name': 'vgvideochat',
        'parent': 'ETmain',
        'components': {c: {'visible': False} for c in _HIDDEN + (
            'popupmessages', 'popupmessages2', 'popupmessages3')},
    }],
}


def cfg(key):
    return CONFIG[key]


def _pidfile(name):
    return os.path.join(cfg('WORK'), name + '.pid')


def alive(name):
    """PID of our own process <name> if it still runs, else 0."""
    try:
        pid = int(open(_pidfile(name)).read())
        os.kill(pid, 0)
        return pid
    except (OSError, ValueError):
        return 0


def stop(name):
    """Stop OUR process <name> (pidfile only, never by name)."""
    pid = alive(name)
    if pid:
        try:
            # the client ignores SIGTERM, so SIGKILL; the pid is ours
            os.kill(pid, signal.SIGKILL)
        except OSError:
            pass
        end = time.time() + 10
        while time.time() < end:
            try:
                os.kill(pid, 0)
            except OSError:
                break
            time.sleep(0.1)
    if os.path.exists(_pidfile(name)):
        os.remove(_pidfile(name))


def start(name, argv, log, env=None):
    p = subprocess.Popen(argv, stdout=open(os.path.join(cfg('WORK'), log), 'w'),
                         stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                         env=env, cwd=cfg('WORK'), start_new_session=True)
    open(_pidfile(name), 'w').write(str(p.pid))
    return p


def wait_log(path, regex, timeout=60.0, start_at=0):
    """Wait until <regex> appears in <path> (from byte <start_at> on).

    Returns the match or None. Logs are buffered: a line can show up a
    few seconds after the event."""
    end = time.time() + timeout
    r = re.compile(regex)
    while time.time() < end:
        try:
            with open(path, errors='replace') as f:
                f.seek(start_at)
                m = r.search(f.read())
                if m:
                    return m
        except FileNotFoundError:
            pass
        time.sleep(0.2)
    return None


def log_size(path):
    try:
        return os.path.getsize(path)
    except OSError:
        return 0


def rcon(command, timeout=0.6):
    """Send <command> to the server console; returns its printout.

    <timeout> is how long to collect the answer: pass a small value for
    commands whose output does not matter (keeps scripted scenes fast)."""
    return _rcon(command, timeout)


def _rcon(command, timeout):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(timeout)
    s.sendto(b'\xff\xff\xff\xffrcon ' + cfg('RCON').encode() + b' ' + command.encode(),
             ('127.0.0.1', cfg('PORT')))
    out = []
    try:
        while True:
            d, _ = s.recvfrom(65535)
            out.append(d[4:].decode('latin1').replace('print\n', '', 1))
    except socket.timeout:
        pass
    s.close()
    return ''.join(out)


# ---------------------------------------------------------------------
# Xvfb
# ---------------------------------------------------------------------
def xvfb_up():
    if alive('xvfb'):
        return
    disp = cfg('DISPLAY')
    start('xvfb', [cfg('XVFB'), disp, '-screen', '0', '%dx%dx24' % (cfg('WIDTH'), cfg('HEIGHT')),
                   '+extension', 'GLX', '-nolisten', 'tcp'], 'xvfb.log')
    sock = '/tmp/.X11-unix/X' + disp.lstrip(':')
    end = time.time() + 15
    while time.time() < end:
        # the socket can be a stale one from an old server: also wait for
        # our process to have written its log line or survived 1 s
        if os.path.exists(sock) and alive('xvfb'):
            time.sleep(1.0)
            if alive('xvfb'):
                return
        time.sleep(0.1)
    raise SystemExit('Xvfb %s did not come up, see %s/xvfb.log' % (disp, cfg('WORK')))


# ---------------------------------------------------------------------
# Server
# ---------------------------------------------------------------------
def _link(src, dst):
    if not os.path.lexists(dst):
        os.symlink(src, dst)


def _server_base():
    base = os.path.join(cfg('WORK'), 'srvbase')
    os.makedirs(os.path.join(base, 'etmain'), exist_ok=True)
    for f in ('pak0.pk3', 'pak1.pk3', 'pak2.pk3'):
        _link(os.path.join(cfg('ETMAIN'), f), os.path.join(base, 'etmain', f))
    v = os.path.join(base, 'vanguard')
    if os.path.isdir(v):
        shutil.rmtree(v)
    os.makedirs(v)
    # symlinks are fine on the SERVER side (it never writes into them)
    for f in os.listdir(cfg('MOD')):
        if f.endswith('.so') or f.endswith('.pk3'):
            os.symlink(os.path.join(cfg('MOD'), f), os.path.join(v, f))
    return base


def server_up(mapname='oasis', sets=()):
    """Start the dedicated server on <mapname> with devmap.

    <sets> are extra command line words ('+set', 'vg_fun', '1', ...): a
    fun cvar that is CVAR_ARCHIVE survives in the server homepath, so a
    clip must set everything it relies on explicitly."""
    stop('server')
    os.makedirs(os.path.join(cfg('SRVHOME'), 'vanguard'), exist_ok=True)
    open(os.path.join(cfg('SRVHOME'), 'vanguard', 'vgrig.cfg'), 'w').write(SERVER_CFG)
    base = _server_base()
    start('server', [os.path.join(cfg('ENGINE'), 'etlded.x86_64'),
                     '+set', 'dedicated', '1', '+set', 'net_ip', '127.0.0.1',
                     '+set', 'net_port', str(cfg('PORT')),
                     '+set', 'fs_basepath', base, '+set', 'fs_homepath', cfg('SRVHOME'),
                     '+set', 'fs_game', 'vanguard', '+set', 'com_ansiColor', '0',
                     '+set', 'rconpassword', cfg('RCON'), '+set', 'omnibot_path', cfg('OMNIBOT'),
                     '+set', 'g_log', 'games.log',
                     '+exec', 'vgrig.cfg'] + list(sets) + ['+devmap', mapname], 'server.log')
    if not wait_log(os.path.join(cfg('WORK'), 'server.log'), r'Omni-bot.*[Ll]oaded|Hunk_Clear|Gamestate', 60):
        print('server: no ready line yet, see server.log')


def games_log():
    return os.path.join(cfg('SRVHOME'), 'vanguard', 'games.log')


# ---------------------------------------------------------------------
# Client
# ---------------------------------------------------------------------
def _client_home(fresh=False):
    home = cfg('CLIHOME')
    if fresh and os.path.isdir(home):
        shutil.rmtree(home)
    cv = os.path.join(home, 'vanguard')
    prof = os.path.join(cv, 'profiles', cfg('NAME'))
    os.makedirs(prof, exist_ok=True)
    # a COPY of the exact server pk3 (same checksum, no download) and
    # nothing else that could shadow the mod's files
    for f in os.listdir(cv):
        if f.endswith('.pk3') or f.endswith('.so') or f.endswith('.tmp'):
            os.remove(os.path.join(cv, f))
    for f in os.listdir(cfg('MOD')):
        if f.endswith('.pk3'):
            shutil.copy(os.path.join(cfg('MOD'), f), cv)
    open(os.path.join(cv, 'autoexec.cfg'), 'w').write(CLIENT_CLEAN)
    open(os.path.join(cv, 'profiles', 'defaultprofile.dat'), 'w').write('"%s"' % cfg('NAME'))
    pc = os.path.join(prof, 'etconfig.cfg')
    old = open(pc).read() if os.path.exists(pc) else ''
    # replace our marked block (the engine rewrites this file on exit
    # and keeps unknown lines, so the block is refreshed every start)
    old = re.sub(r'// vgrig begin.*?// vgrig end\n', '', old, flags=re.S)
    open(pc, 'w').write(old + '\n// vgrig begin\n' + CLIENT_CLEAN + '// vgrig end\n')
    import json
    open(os.path.join(prof, 'hud.dat'), 'w').write(json.dumps(VIDEO_HUD, indent=1))
    pidf = os.path.join(prof, 'profile.pid')
    if os.path.exists(pidf):
        os.remove(pidf)
    base = os.path.join(cfg('WORK'), 'clibase', 'etmain')
    os.makedirs(base, exist_ok=True)
    for f in ('pak0.pk3', 'pak1.pk3', 'pak2.pk3'):
        _link(os.path.join(cfg('ETMAIN'), f), os.path.join(base, f))
    return os.path.join(cfg('WORK'), 'clibase')


def client_argv(lang='en', extra=()):
    base = _client_home()
    return [os.path.join(cfg('ENGINE'), 'etl.x86_64'),
            '+set', 'fs_basepath', base, '+set', 'fs_homepath', cfg('CLIHOME'),
            '+set', 'fs_game', 'vanguard',
            '+set', 'r_mode', '-1', '+set', 'r_customwidth', str(cfg('WIDTH')),
            '+set', 'r_customheight', str(cfg('HEIGHT')), '+set', 'r_fullscreen', '0',
            # SDL2 sound on the dummy driver: the mixer runs, so the
            # video capture gets the game sound, but nothing plays
            '+set', 's_initsound', '1',
            '+set', 'com_introplayed', '1', '+set', 'cl_autoupdate', '0',
            '+set', 'net_port', str(cfg('CLIPORT')), '+set', 'in_nograb', '1',
            '+set', 'cl_lang', lang, '+set', 'name', cfg('NAME'),
            '+set', 'logfile', '2', '+set', 'rate', '90000'] + list(extra)


def client_env():
    return dict(os.environ, DISPLAY=cfg('DISPLAY'), SDL_AUDIODRIVER='dummy')


def client_log():
    return os.path.join(cfg('WORK'), 'client.log')


def client_up(lang='en', extra=(), connect=True):
    stop('client')
    xvfb_up()
    args = list(extra)
    if connect:
        args += ['+connect', '127.0.0.1:%d' % cfg('PORT')]
    start('client', client_argv(lang, args), 'client.log', env=client_env())
    if not wait_log(client_log(), r'Initializing vanguard (ui|cgame)|CL_InitCGame|ui module', 90):
        print('client: no ui/cgame line yet, see client.log')


def cmd(commands, timeout=10.0):
    """Run console commands in the client via the F9 bind.

    Waits until the client log shows the cfg was executed (the log is
    buffered, so this can take a moment). Works in game only: in menus
    the ui eats key binds."""
    path = os.path.join(cfg('CLIHOME'), 'vanguard', 'vgrig.cfg')
    open(path, 'w').write(commands + '\n')
    at = log_size(client_log())
    subprocess.run(['xdotool', 'key', 'F9'], env=client_env(), check=False)
    return wait_log(client_log(), r'execing vgrig\.cfg', timeout, at) is not None


def key(*keys, delay_ms=None):
    """Press keys on the rig display (keyboard only - never clicks)."""
    argv = ['xdotool', 'key']
    if delay_ms is not None:
        argv += ['--delay', str(delay_ms)]
    subprocess.run(argv + list(keys), env=client_env(), check=False)


def type_text(text, delay_ms=60):
    """Type <text> as key presses into the focused field (the chat line).
    Only for in-game text fields, never for menus (letters there are
    button shortcuts). Plain ASCII: the X keymap of Xvfb has no umlauts."""
    subprocess.run(['xdotool', 'type', '--delay', str(delay_ms), text], env=client_env(), check=False)


def keydown(k):
    subprocess.run(['xdotool', 'keydown', k], env=client_env(), check=False)


def keyup(k):
    subprocess.run(['xdotool', 'keyup', k], env=client_env(), check=False)


def mouse_rel(dx, dy):
    """Relative mouse motion (turns the view in game; no click)."""
    subprocess.run(['xdotool', 'mousemove_relative', '--', str(dx), str(dy)],
                   env=client_env(), check=False)


def ensure_flag(command, flag, tries=3):
    """Switch a toggle cheat (god, notarget) ON in the client.

    Both are toggles and both are lost on a respawn, so the client log's
    newest "<flag> ON/OFF" line decides whether one more toggle is
    needed."""
    for _ in range(tries):
        at = log_size(client_log())
        cmd(command)
        m = wait_log(client_log(), flag + r' (ON|OFF)', 5, at)
        if m and m.group(1) == 'ON':
            return True
    return False


def mouse_down():
    """Press (and keep) the primary fire button. In game only: in a menu
    a button press would click wherever the cursor is."""
    subprocess.run(['xdotool', 'mousedown', '1'], env=client_env(), check=False)


def mouse_up():
    subprocess.run(['xdotool', 'mouseup', '1'], env=client_env(), check=False)


def fire(seconds=0.3):
    """Hold the primary fire button for <seconds> (in game only)."""
    mouse_down()
    time.sleep(seconds)
    mouse_up()


def slots():
    """{slot: {'team': t, 'health': h, 'weapon': w, 'pos': (x, y, z)}} from
    the sv_cheats test tool `vg_funtest show all` (VanguardMod)."""
    out = {}
    for m in re.finditer(r'slot=(\d+) team=(\d+) class=(\d+) health=(-?\d+) limbo=(\d) .*?weapon=(-?\d+).*?pos=(-?\d+),(-?\d+),(-?\d+)',
                         rcon('vg_funtest show all')):
        out[int(m.group(1))] = {'team': int(m.group(2)), 'cls': int(m.group(3)), 'health': int(m.group(4)),
                                'limbo': int(m.group(5)), 'weapon': int(m.group(6)),
                                'pos': (int(m.group(7)), int(m.group(8)), int(m.group(9)))}
    return out


def down(what='all'):
    names = ['client', 'server', 'xvfb'] if what == 'all' else [what]
    for n in names:
        stop(n)


def up(mapname='oasis', sets=(), lang='en'):
    os.makedirs(cfg('WORK'), exist_ok=True)
    xvfb_up()
    server_up(mapname, sets)
    client_up(lang)


def main(argv):
    if not argv or argv[0] in ('-h', '--help'):
        # usage = the module docstring; --help is not an error
        print(__doc__)
        return 0 if argv else 2
    c, a = argv[0], argv[1:]
    if c == 'up':
        mapname = a[0] if a and not a[0].startswith('+') else 'oasis'
        sets = a[1:] if a and not a[0].startswith('+') else a
        up(mapname, sets)
    elif c == 'client':
        lang = 'en'
        if '--lang' in a:
            i = a.index('--lang')
            lang = a[i + 1]
            a = a[:i] + a[i + 2:]
        client_up(lang, a)
    elif c == 'cmd':
        print('ok' if cmd(' '.join(a)) else 'no exec line in client.log')
    elif c == 'rcon':
        sys.stdout.write(rcon(' '.join(a)))
    elif c == 'down':
        down(a[0] if a else 'all')
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
