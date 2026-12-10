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
"""render - turn a recorded ET demo into an AVI, frame-exact, with sound.

Why the engine renders and not a screen recorder: ET: Legacy's `video`
command plays the demo with a FIXED time step (one video frame per
1/cl_aviFrameRate s of game time, however long the software renderer
needs for it) and writes the mixer's output for exactly that time step
next to it. So a 1080p clip renders correctly on a machine that manages
5 fps live, and picture and sound stay in sync. A screen grab of the live
game would drop frames and has no sound on a headless box.

How: a fresh client (no server needed) starts with `+exec vgrender.cfg`:

    set nextdemo quit         (meant to end the client after the demo;
                               render.py does not rely on it)
    demo <name>
    wait 30                   (video refuses to start before the demo is
                               in game - the first frames of a demo load)
    video <out>

The engine writes <homepath>/vanguard/videos/<out>.avi (uncompressed
BGR + 16-bit PCM), split into <out>.avi_, <out>.avi__ ... at 2 GB, and
prints "Wrote N:M (v:a) frames to: ..." for every part. render.py prints
the part list; give all of them to encode.py in that order. Expect ~6 MB per 1080p frame on disk until encode.py
has made the MP4; delete the AVI afterwards.

Usage:
  render.py <demo> [--out NAME] [--lang en|de] [--fps 30]
            [--set cvar value ...]   (client cvars for the playback, e.g.
                                      --set cg_draw2D 0)
            [--encode BASE [--start S] [--duration S] [--poster-at S]
             [--sheet PNG] [--keep-avi]]  (encode.py in one go, then the
                                           AVI parts are deleted)
            [--stream]   (compress every AVI part as soon as the engine
                          closes it and delete the raw part at once)
            [--seek S --length L]   (only the window S .. S+L s of the demo)

--seek S --length L render only a window of the demo: the engine's
`seek S` jumps to S seconds after the demo's first snapshot (absolute,
so the window starts at the same demo time in every run and language),
then `video` runs for L seconds (`wait 2*L*fps`: in a video capture
every frame is one fixed time step, so a frame count is demo time; the
command buffer runs twice per frame) and
`stopvideo` ends it. Why: a 1080p render runs at ~4-7 frames/s on the rig
box, a 5.5-minute demo took ~90 minutes per language on a busy machine;
the One in the Chamber video renders only the windows its cut uses
(EN and DE from the same windows, so one cut list fits both). The
window's frame 0 lands on a snapshot (50 ms grid), so check the exact
moment of a hit on the frames before placing it on a beat.

--stream exists for long demos: a 4-minute Hide 'n Seek demo is ~7200
frames, ~43 GB of raw AVI at 1080p - more than the disk of the rig box
has free. With --stream each 2 GB part becomes a near-lossless MKV
(x264 CRF 12 + the PCM sound untouched, ~1/40 of the size) while the
engine renders the next one, so at most two raw parts exist at a time.
The MKV parts join without a gap like the AVI parts (same frame
boundaries, own sound each); encode.py takes them the same way.
"""
import argparse
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import etrig  # noqa: E402  (sibling module)


def _parts(log, home):
    parts, frames = [], 0
    try:
        with open(log, errors='replace') as f:
            for m in re.finditer(r'Wrote (\d+):(\d+) \(v:a\) frames to: (\S+?\.avi_*)(?![_\w])', f.read()):
                frames += int(m.group(1))
                parts.append(os.path.join(home, 'vanguard', m.group(3)))
    except FileNotFoundError:
        pass
    return parts, frames


def _squeeze(avi):
    """One closed AVI part -> <part>.mkv (near-lossless), raw part deleted.

    CRF 12 'veryfast': visually lossless for footage that is encoded
    again afterwards (the final clip uses CRF 20+), fast enough to keep
    up with the engine (~11 s of video per part, rendered in ~80 s)."""
    import encode
    mkv = avi + '.mkv'
    encode.run([encode.ffmpeg_exe(), '-hide_banner', '-v', 'error', '-y', '-i', avi,
                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-pix_fmt', 'yuv420p',
                '-c:a', 'copy', mkv])
    os.remove(avi)
    return mkv


def render(demo, out=None, lang='en', fps=30, sets=(), timeout=3600, stream=False, seek=None, length=None):
    out = out or demo
    home = etrig.cfg('CLIHOME')
    vdir = os.path.join(home, 'vanguard', 'videos')
    if os.path.isdir(vdir):
        for f in os.listdir(vdir):
            if f.startswith(out + '.avi'):
                os.remove(os.path.join(vdir, f))
    lines = ['set nextdemo quit', 'set cl_aviFrameRate %d' % fps]
    lines += ['set %s "%s"' % (k, v) for k, v in sets]
    lines += ['demo %s' % demo, 'wait 30']
    if seek is not None:
        # jump to the window (absolute demo time), let cgame settle for a
        # few frames before the capture starts
        lines += ['seek %.3f' % seek, 'wait 5']
    lines += ['video %s' % out]
    if length:
        # the engine runs the command buffer twice per frame (Com_Frame),
        # and "wait" counts those runs: L s = 2*L*fps waits (measured: a
        # "wait 120" gave 60 video frames)
        lines += ['wait %d' % int(round(2 * length * fps)), 'stopvideo']
    open(os.path.join(home, 'vanguard', 'vgrender.cfg'), 'w').write('\n'.join(lines) + '\n')

    etrig.stop('client')
    etrig.xvfb_up()
    log = os.path.join(etrig.cfg('WORK'), 'render.log')
    etrig.start('client', etrig.client_argv(lang, ['+exec', 'vgrender.cfg']), 'render.log',
                env=etrig.client_env())
    t0 = time.time()
    # The engine closes an AVI just before it would pass 2 GB (about 11 s
    # of 1080p raw video) and goes on in "<name>.avi_", "<name>.avi__", ...
    # So wait for the END of the demo - "nextdemo quit" makes the client
    # exit - and collect every "Wrote" line; encode.py joins the parts.
    # "nextdemo quit" did not end the client on this engine build, so the
    # end is detected from the files: the newest part has been written
    # ("Wrote" line) and no next part appears within 3 s.
    end = time.time() + timeout
    quiet_since = None
    squeezed = {}
    while etrig.alive('client') and time.time() < end:
        parts, frames = _parts(log, home)
        if stream:
            # every part with a "Wrote" line is closed: squeeze it now
            # (the last one too - the check below then sees no next part)
            for p in parts:
                if p not in squeezed:
                    squeezed[p] = _squeeze(p)
        # (with --stream the closed parts are gone: their MKV counts)
        if parts and not os.path.exists(parts[-1] + '_') and (not stream or parts[-1] in squeezed):
            quiet_since = quiet_since or time.time()
            if time.time() - quiet_since > 3:
                break
        else:
            quiet_since = None
        time.sleep(0.5)
    etrig.stop('client')
    parts, frames = _parts(log, home)
    if not parts:
        raise SystemExit('render: no "Wrote ... frames" line, see %s' % log)
    if stream:
        for p in parts:
            if p not in squeezed:
                squeezed[p] = _squeeze(p)
        parts = [squeezed[p] for p in parts]
    print('render: %d video frames (%.1f s) in %d part(s), %.0f s'
          % (frames, frames / float(fps), len(parts), time.time() - t0))
    for p in parts:
        print('  ' + p)
    return parts


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('demo', help='demo name in <homepath>/vanguard/demos (no extension)')
    p.add_argument('--out', help='video name (default: the demo name)')
    p.add_argument('--lang', default='en', help='cl_lang for the playback (en, de)')
    p.add_argument('--fps', type=int, default=30)
    p.add_argument('--set', nargs=2, action='append', default=[], metavar=('CVAR', 'VALUE'))
    p.add_argument('--encode', metavar='BASE',
                   help='run encode.py on the parts right away (BASE.mp4 + BASE.png), then delete them')
    p.add_argument('--start', type=float, default=0.0, help='with --encode: cut start (s)')
    p.add_argument('--duration', type=float, help='with --encode: clip length (s)')
    p.add_argument('--poster-at', type=float, help='with --encode: poster time in the clip (s)')
    p.add_argument('--sheet', help='with --encode: 1 frame/s check sheet PNG')
    p.add_argument('--keep-avi', action='store_true', help='with --encode: keep the raw AVI parts')
    p.add_argument('--stream', action='store_true',
                   help='compress each AVI part to MKV as soon as it is closed (long demos, small disks)')
    p.add_argument('--seek', type=float, help='start the capture S seconds into the demo (engine "seek")')
    p.add_argument('--length', type=float, help='capture only L seconds, then stopvideo')
    a = p.parse_args(argv)
    parts = render(a.demo, a.out, a.lang, a.fps, a.set, stream=a.stream, seek=a.seek, length=a.length)
    if a.encode:
        import encode
        encode.encode(parts, a.encode, a.start, a.duration, a.poster_at, sheet=a.sheet)
        if not a.keep_avi:
            # ~6 MB per 1080p frame: never leave them lying around
            for part in parts:
                os.remove(part)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
