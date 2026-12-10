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
"""wavcheck - check a WAV sound the way ET: Legacy will load it.

Why this exists: ETL's WAV reader (src/client/snd_codec_wav.c) reads the
channel count, rate and bit depth from the "fmt " chunk but never looks at the
format tag. A 32-bit float or ADPCM WAV - the default export of some editors -
is therefore read as if it were integer PCM and plays as loud noise. The
loader (snd_mem.c) also only expects 11025, 22050 or 44100 Hz. Mono matters
for weapon sounds: they are positioned in 3D, and a stereo file is not
spatialised the same way.

Loop points: ET loops a looping sound (trap_S_AddLoopingSound) from the first
to the last sample. Loop markers in a "smpl" or "cue " chunk are ignored, so a
loop such as venom_fire.wav must be cut to loop seamlessly as a whole file.
This script reports such chunks and estimates whether the seam clicks.

Standard library only (Python 3.9+).

Usage:
    wavcheck.py [--strict] [--loop] FILE...
    wavcheck.py --venom FILE...

Exit codes: 0 = OK, 1 = a check failed (errors, or warnings with --strict),
2 = usage error or unreadable file.
"""

from __future__ import annotations

import argparse
import os
import struct
import sys
import zipfile
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

ERROR = "ERROR"
WARN = "WARN"
INFO = "INFO"

FORMAT_PCM = 1
FORMAT_EXTENSIBLE = 0xFFFE
# Sub-format GUID of PCM inside WAVE_FORMAT_EXTENSIBLE (KSDATAFORMAT_SUBTYPE_PCM).
PCM_GUID_TAIL = b"\x00\x00\x00\x00\x10\x00\x80\x00\x00\xaa\x00\x38\x9b\x71"
FORMAT_NAMES = {1: "PCM", 2: "MS ADPCM", 3: "IEEE float", 6: "A-law", 7: "mu-law",
                0x11: "IMA ADPCM", 0x55: "MP3", FORMAT_EXTENSIBLE: "extensible"}
ENGINE_RATES = (11025, 22050, 44100)

# Venom sounds, wishlist §3.3: (min seconds, max seconds, loops?). The ranges
# follow the gameplay defaults (spin-up 0.6 s, spin-down 1.0 s, reload 3.5 s).
VENOM_WAV_RULES = {
    "venom_spinup.wav": (0.5, 0.8, False),
    "venom_fire.wav": (0.5, 1.0, True),
    "venom_spindown.wav": (0.8, 1.2, False),
    "venom_reload.wav": (3.0, 3.5, False),
    "venom_fire_far.wav": (0.5, 1.0, True),
    "venom_empty.wav": (0.0, 0.3, False),
    "venom_pickup.wav": (0.0, 0.5, False),
}


@dataclass
class WavInfo:
    name: str
    size_bytes: int
    format_tag: int = 0
    channels: int = 0
    rate: int = 0
    bits: int = 0
    frames: int = 0
    chunks: List[str] = field(default_factory=list)
    first: Optional[int] = None   # first sample of channel 0
    last: Optional[int] = None    # last sample of channel 0
    mean_step: float = 0.0        # mean |s[i+1]-s[i]| of channel 0
    issues: List[Tuple[str, str]] = field(default_factory=list)

    @property
    def seconds(self) -> float:
        return self.frames / self.rate if self.rate else 0.0

    def add(self, level: str, msg: str) -> None:
        self.issues.append((level, msg))

    def count(self, level: str) -> int:
        return sum(1 for lvl, _ in self.issues if lvl == level)


def read_input(spec: str) -> Tuple[str, bytes]:
    # Same "archive.pk3:inner/path" convention as tgacheck/md3check.
    from tgacheck import read_input as _read  # local module, same folder
    return _read(spec)


def _samples_ch0(raw: bytes, bits: int, channels: int):
    """Yield channel-0 samples as signed ints (8-bit WAV is unsigned)."""
    width = bits // 8
    step = width * channels
    for pos in range(0, len(raw) - step + 1, step):
        chunk = raw[pos:pos + width]
        if width == 1:
            yield chunk[0] - 128
        else:  # 16/24/32-bit integer PCM is signed little-endian
            yield int.from_bytes(chunk, "little", signed=True)


def parse_wav(name: str, data: bytes) -> WavInfo:
    """Walk the RIFF chunks, read fmt/data and run the engine-side checks."""
    info = WavInfo(name=name, size_bytes=len(data))
    if len(data) < 12 or data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        info.add(ERROR, "not a RIFF/WAVE file")
        return info
    pos = 12
    fmt = None
    pcm = None
    while pos + 8 <= len(data):
        cid, clen = struct.unpack("<4sI", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + clen]
        info.chunks.append(cid.decode("latin-1"))
        if cid == b"fmt ":
            fmt = body
        elif cid == b"data":
            pcm = body
            if len(body) < clen:
                info.add(WARN, f"data chunk claims {clen} bytes, file has {len(body)}")
        pos += 8 + clen + (clen & 1)  # chunks are padded to even length
    if fmt is None or len(fmt) < 16:
        info.add(ERROR, "no valid 'fmt ' chunk")
        return info
    if pcm is None:
        info.add(ERROR, "no 'data' chunk")
        return info
    info.format_tag, info.channels, info.rate, _brate, _align, info.bits = struct.unpack("<HHIIHH", fmt[:16])

    is_pcm = info.format_tag == FORMAT_PCM
    if info.format_tag == FORMAT_EXTENSIBLE and len(fmt) >= 40:
        # Extensible header: the real format is the sub-format GUID. ETL
        # skips the extra bytes, so extensible PCM still loads correctly.
        is_pcm = fmt[24:26] == b"\x01\x00" and fmt[26:40] == PCM_GUID_TAIL
    if not is_pcm:
        fname = FORMAT_NAMES.get(info.format_tag, f"format {info.format_tag}")
        info.add(ERROR, f"{fname} is not integer PCM; ET: Legacy ignores the format tag and would"
                 " play this as noise. Export as 16-bit signed PCM")
        return info
    if info.channels < 1 or info.bits < 8 or info.bits % 8:
        info.add(ERROR, f"unsupported layout: {info.channels} channels, {info.bits} bits")
        return info
    if info.rate == 0:
        info.add(ERROR, "sample rate is 0")
        return info

    info.frames = len(pcm) // (info.bits // 8 * info.channels)
    if info.bits != 16:
        info.add(WARN, f"{info.bits}-bit; use 16-bit (8-bit sounds noisy, the engine converts"
                 " everything to 16-bit anyway)")
    if info.rate not in ENGINE_RATES:
        info.add(WARN, f"{info.rate} Hz; the engine expects 11025, 22050 or 44100 Hz")
    if info.channels != 1:
        info.add(WARN, f"{info.channels} channels; use mono for sounds played in the world")
    if "smpl" in info.chunks or "cue " in info.chunks:
        info.add(INFO, "file has loop/cue markers; ET ignores them and loops the whole file")
    if info.frames == 0:
        info.add(ERROR, "no samples")
        return info

    # Seam estimate for loops: compare the jump from the last sample back to
    # the first with the average sample-to-sample step inside the file.
    prev = None
    total = 0
    n = 0
    for s in _samples_ch0(pcm, info.bits, info.channels):
        if prev is None:
            info.first = s
        else:
            total += abs(s - prev)
            n += 1
        prev = s
    info.last = prev
    info.mean_step = total / n if n else 0.0
    return info


def loop_seam_ok(info: WavInfo) -> bool:
    """Heuristic: a seam jump up to 4x the mean step (plus 1 % of full scale)
    is inaudible; above that you usually hear a click at every loop."""
    if info.first is None or info.last is None:
        return True
    full_scale = 1 << (info.bits - 1)
    return abs(info.last - info.first) <= 4 * info.mean_step + 0.01 * full_scale


def apply_loop_rule(info: WavInfo) -> None:
    if info.count(ERROR):
        return
    if not loop_seam_ok(info):
        info.add(WARN, f"loop seam jumps {abs(info.last - info.first)} (mean step {info.mean_step:.0f});"
                 " expect a click each time the loop restarts - cut at zero crossings or crossfade")


def venom_rules(info: WavInfo, path: str) -> None:
    base = os.path.basename(path.split(" (")[0]).lower()
    rule = VENOM_WAV_RULES.get(base)
    if rule is None:
        info.add(WARN, "not a file name from the Venom asset list (wishlist §3.3)")
        return
    if info.count(ERROR):
        return
    lo, hi, loops = rule
    if info.rate != 22050:
        info.add(WARN, f"{info.rate} Hz; the wishlist asks for 22050 Hz (44100 Hz also loads)")
    if not lo <= info.seconds <= hi:
        info.add(WARN, f"{info.seconds:.2f} s; wishlist asks for {lo:g}-{hi:g} s")
    if loops:
        apply_loop_rule(info)


def report(info: WavInfo, out=None) -> None:
    # Resolve stdout at call time (not as a default argument) so callers and
    # tests can redirect it.
    out = out or sys.stdout
    print(f"== {info.name} ==", file=out)
    if info.rate:
        fname = FORMAT_NAMES.get(info.format_tag, f"format {info.format_tag}")
        print(f"format:    {fname}, {info.bits}-bit, {info.rate} Hz,"
              f" {'mono' if info.channels == 1 else f'{info.channels} channels'}", file=out)
        print(f"length:    {info.seconds:.3f} s ({info.frames} samples)", file=out)
    print(f"chunks:    {' '.join(info.chunks) or '-'}", file=out)
    for level, msg in info.issues:
        print(f"  {level}: {msg}", file=out)
    e, w = info.count(ERROR), info.count(WARN)
    print(f"result:    {'FAIL' if e else 'OK'} ({e} errors, {w} warnings)", file=out)


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Check WAV sounds against the ET: Legacy loader rules.")
    ap.add_argument("files", nargs="+", help="file.wav or archive.pk3:path/inside.wav")
    ap.add_argument("--loop", action="store_true", help="also check that the file loops without a click")
    ap.add_argument("--venom", action="store_true", help="apply the Venom rules (wishlist §3.3) by file name")
    ap.add_argument("--strict", action="store_true", help="treat warnings as failures")
    args = ap.parse_args(argv)
    rc = 0
    for spec in args.files:
        try:
            name, data = read_input(spec)
        except (OSError, zipfile.BadZipFile) as exc:
            print(f"== {spec} ==\n  ERROR: cannot read: {exc}")
            rc = max(rc, 2)
            continue
        info = parse_wav(name, data)
        if args.venom:
            venom_rules(info, name)
        elif args.loop:
            apply_loop_rule(info)
        report(info)
        if info.count(ERROR) or (args.strict and info.count(WARN)):
            rc = max(rc, 1)
    return rc


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    sys.exit(main())
