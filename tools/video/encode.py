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
"""encode - cut the engine's raw AVI into a small MP4 (+ WebM) and a poster.

Why these settings:
- H.264 High, yuv420p, +faststart: plays inline on GitHub, in every
  browser and on phones; faststart puts the index first so the player
  starts before the whole file is loaded.
- CRF 23 with a bitrate cap (default 1800 kbit/s): CRF keeps quiet
  scenes small, the cap keeps busy scenes (smoke, explosions) from
  blowing a 30 s clip past ~8 MB, the size we keep clips under so the
  repository stays light.
- AAC 128 kbit/s, loudness-normalised (EBU R128, -16 LUFS): the game's
  own mix is quiet and differs from map to map; normalised clips play at
  the same volume one after another. Game sound only, never music.
- Short fades (0.25 s) at the cut points so a clip does not start or
  stop mid-gunshot.
- The poster PNG is one frame of the clip at 1280x720 (the README /
  player shows it before playback).
- The check sheet (--sheet) puts one frame per second side by side: we
  look at every one before a clip is published (console, chat, cursor,
  debug text, menus where they do not belong).

ffmpeg: no system ffmpeg is needed - `pip install imageio-ffmpeg` (in a
venv, a tool only) ships a static binary; this script finds it. Pillow is
needed for --sheet only.

Usage:
  encode.py <in.avi> [<in.avi_> ...] <out-base> [--start S] [--duration S] [--poster-at S]
            [--crf 23] [--maxrate 1800k] [--scale WxH] [--webm]
            [--sheet <png>] [--no-loudnorm] [--no-fade]
  -> <out-base>.mp4, <out-base>.png (poster), optional <out-base>.webm
"""
import argparse
import json
import os
import subprocess
import sys


def ffmpeg_exe():
    """Path of the ffmpeg binary: $FFMPEG, imageio-ffmpeg, or PATH."""
    if os.environ.get('FFMPEG'):
        return os.environ['FFMPEG']
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        return 'ffmpeg'


def run(argv):
    r = subprocess.run(argv, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stderr[-4000:])
        raise SystemExit('ffmpeg failed (%d)' % r.returncode)
    return r


def probe_duration(path):
    """Duration in seconds, read from ffmpeg's own banner (no ffprobe in
    the imageio-ffmpeg wheel)."""
    r = subprocess.run([ffmpeg_exe(), '-hide_banner', '-i', path], capture_output=True, text=True)
    for line in r.stderr.splitlines():
        line = line.strip()
        if line.startswith('Duration:'):
            hms = line.split(',')[0].split()[1]
            h, m, s = hms.split(':')
            return int(h) * 3600 + int(m) * 60 + float(s)
    raise SystemExit('cannot read the duration of %s' % path)


def join_parts(parts, workdir):
    """One input for ffmpeg from the engine's AVI parts (<name>.avi,
    <name>.avi_, ...): a concat list. The parts are cut at frame
    boundaries with their own audio, so they join without a gap."""
    if len(parts) == 1:
        return ['-i', parts[0]]
    lst = os.path.join(workdir, os.path.basename(parts[0]) + '.concat.txt')
    with open(lst, 'w') as f:
        for p in parts:
            f.write("file '%s'\n" % os.path.abspath(p).replace("'", "'\\''"))
    return ['-f', 'concat', '-safe', '0', '-i', lst]


def encode(srcs, base, start=0.0, duration=None, poster_at=None, crf=23, maxrate='1800k',
           scale=None, webm=False, sheet=None, loudnorm=True, fade=True, drop=()):
    ff = ffmpeg_exe()
    if isinstance(srcs, str):
        srcs = [srcs]
    total = sum(probe_duration(p) for p in srcs)
    if duration is None:
        duration = total - start
    duration = min(duration, total - start)
    in_duration = duration    # what is read; `duration` = what the clip lasts
    vf, af = [], []
    # drop = [(a, b), ...]: spans (seconds into the cut) taken out of the
    # clip, picture and sound alike - a live take cannot be repeated
    # frame for frame, so a stray frame (the menu cursor before it is
    # parked, a server address while the browser loads) is cut out
    # instead. The clip gets shorter by their length.
    if drop:
        keep = '+'.join('between(t,%.3f,%.3f)' % (a, b) for a, b in drop)
        vf += ["select='not(%s)'" % keep, 'setpts=N/FRAME_RATE/TB']
        af += ["aselect='not(%s)'" % keep, 'asetpts=N/SR/TB']
        duration -= sum(b - a for a, b in drop)
    if scale:
        w, h = scale.lower().split('x')
        vf.append('scale=%s:%s:flags=lanczos' % (w, h))
    if fade:
        d = 0.25
        vf += ['fade=t=in:st=0:d=%g' % d, 'fade=t=out:st=%g:d=%g' % (max(duration - d, 0), d)]
        af += ['afade=t=in:st=0:d=%g' % d, 'afade=t=out:st=%g:d=%g' % (max(duration - d, 0), d)]
    if loudnorm:
        af.append('loudnorm=I=-16:TP=-1.5:LRA=11')
    vf.append('format=yuv420p')
    os.makedirs(os.path.dirname(os.path.abspath(base)), exist_ok=True)
    cut = ['-ss', '%.3f' % start, '-t', '%.3f' % in_duration] + join_parts(srcs, os.path.dirname(os.path.abspath(base)))

    mp4 = base + '.mp4'
    run([ff, '-hide_banner', '-y'] + cut +
        ['-vf', ','.join(vf), '-af', ','.join(af) if af else 'anull',
         '-c:v', 'libx264', '-preset', 'slow', '-profile:v', 'high', '-crf', str(crf),
         '-maxrate', maxrate, '-bufsize', '%dk' % (2 * int(maxrate.rstrip('k'))),
         '-pix_fmt', 'yuv420p', '-g', '60',
         '-c:a', 'aac', '-b:a', '128k', '-ar', '48000',
         '-movflags', '+faststart', mp4])
    out = {'mp4': mp4, 'duration': round(duration, 2), 'mp4_bytes': os.path.getsize(mp4)}

    if webm:
        wm = base + '.webm'
        run([ff, '-hide_banner', '-y'] + cut +
            ['-vf', ','.join(vf), '-af', ','.join(af) if af else 'anull',
             '-c:v', 'libvpx-vp9', '-crf', '36', '-b:v', '0', '-row-mt', '1',
             '-deadline', 'good', '-cpu-used', '4',
             '-c:a', 'libopus', '-b:a', '96k', wm])
        out['webm'] = wm
        out['webm_bytes'] = os.path.getsize(wm)

    # poster from the FINISHED mp4 (what viewers see), default 40 % in
    at = poster_at if poster_at is not None else duration * 0.4
    png = base + '.png'
    # 1280x720 like every in-game PNG in this repository (README
    # "Conventions"); a 1080p PNG would be ~2 MB per poster
    run([ff, '-hide_banner', '-y', '-ss', '%.3f' % at, '-i', mp4, '-frames:v', '1',
         '-vf', 'scale=1280:-2:flags=lanczos', png])
    out['poster'] = png

    if sheet:
        make_sheet(mp4, sheet, duration)
        out['sheet'] = sheet
    print(json.dumps(out, indent=1))
    return out


def make_sheet(video, sheet, duration, cols=4, thumb=(640, 360)):
    """One frame per second of <video>, in a grid, timestamps on top."""
    from PIL import Image, ImageDraw
    import tempfile
    ff = ffmpeg_exe()
    with tempfile.TemporaryDirectory() as tmp:
        run([ff, '-hide_banner', '-y', '-i', video, '-vf', 'fps=1,scale=%d:%d' % thumb,
             os.path.join(tmp, 'f%04d.png')])
        frames = sorted(f for f in os.listdir(tmp) if f.endswith('.png'))
        rows = (len(frames) + cols - 1) // cols
        im = Image.new('RGB', (cols * thumb[0], rows * (thumb[1] + 20)), (0, 0, 0))
        d = ImageDraw.Draw(im)
        for i, f in enumerate(frames):
            x, y = (i % cols) * thumb[0], (i // cols) * (thumb[1] + 20)
            im.paste(Image.open(os.path.join(tmp, f)), (x, y + 20))
            d.text((x + 4, y + 4), '%d s' % i, fill=(255, 255, 0))
        im.save(sheet)


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('src', nargs='+', help='the AVI part(s) from render.py, in order')
    p.add_argument('base', help='output path without extension')
    p.add_argument('--start', type=float, default=0.0)
    p.add_argument('--duration', type=float)
    p.add_argument('--poster-at', type=float)
    p.add_argument('--crf', type=int, default=23)
    p.add_argument('--maxrate', default='1800k')
    p.add_argument('--scale', help='e.g. 1280x720 (default: keep the render size)')
    p.add_argument('--webm', action='store_true')
    p.add_argument('--sheet', help='write a 1 frame/s check sheet PNG here')
    p.add_argument('--no-loudnorm', action='store_true')
    p.add_argument('--no-fade', action='store_true')
    p.add_argument('--drop', nargs=2, type=float, action='append', default=[], metavar=('FROM', 'TO'),
                   help='cut this span (s into the cut) out of the clip; repeatable')
    a = p.parse_args(argv)
    encode(a.src, a.base, a.start, a.duration, a.poster_at, a.crf, a.maxrate, a.scale,
           a.webm, a.sheet, not a.no_loudnorm, not a.no_fade, [tuple(d) for d in a.drop])
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
