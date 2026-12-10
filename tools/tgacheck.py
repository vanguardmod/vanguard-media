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
"""tgacheck - check a TGA texture the way the ET: Legacy renderer will load it.

Why this exists: a texture that "looks fine" in an image editor can still be
refused or silently degraded by the game. The rules below are taken from the
ETLegacy 2.83 loader (src/renderercommon/tr_image_tga.c) and image upload code
(src/renderer/tr_image.c), not from the TGA spec, because only the game's
behaviour matters for a mod asset:

* image type 2 (uncompressed true colour), 3 (grey) or 10 (RLE true colour)
  load; everything else (colour-mapped type 1/9, grey RLE type 11) is refused
  with a console warning and the surface turns into the default shader;
* true colour must be 24 or 32 bit; 15/16-bit and colour maps are refused;
* sizes that are not a power of two are resampled up to the next power of two
  on upload (blurry and wastes memory), so we flag them;
* RLE (type 10) loads in ETL, but a broken RLE stream or one that ends early is
  only noticed in game, and some older tools mishandle runs that cross rows; we
  decode the stream completely and recommend saving uncompressed;
* 32 bit means "has alpha" to the engine; it ignores the alpha-bit count in the
  descriptor byte, but editors use it when re-opening the file, so a mismatch
  is worth a warning.

Standard library only, so it runs on any Python 3.9+ without installing
anything (the asset makers work on Windows, Linux and macOS).

Usage:
    tgacheck.py [--need-alpha] [--size WxH] [--max-size N] [--strict] FILE...
    tgacheck.py --venom FILE...

FILE may be a path on disk or ARCHIVE.pk3:path/inside.tga (read straight from
a pk3/zip without extracting it).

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

# Image types the ETL loader accepts (tr_image_tga.c, LoadTGA).
TYPE_NAMES = {
    0: "no image data",
    1: "colour-mapped",
    2: "uncompressed true colour",
    3: "uncompressed grey",
    9: "RLE colour-mapped",
    10: "RLE true colour",
    11: "RLE grey",
}
LOADABLE_TYPES = (2, 3, 10)

# Largest side we recommend for a weapon skin. The engine can load bigger
# ones, but ET weapon textures are 256-512 px and the wishlist asks for at
# most 512x512 (first person) / 256x256 (world).
DEFAULT_MAX_SIDE = 1024


@dataclass
class TgaInfo:
    """What the header and pixel data say about one TGA file."""

    name: str
    size_bytes: int
    image_type: int = 0
    colormap_type: int = 0
    width: int = 0
    height: int = 0
    pixel_size: int = 0
    descriptor: int = 0
    id_length: int = 0
    # Filled in only when the pixel data could be decoded.
    alpha_min: Optional[int] = None
    alpha_max: Optional[int] = None
    issues: List[Tuple[str, str]] = field(default_factory=list)

    @property
    def rle(self) -> bool:
        return self.image_type in (9, 10, 11)

    @property
    def alpha_bits(self) -> int:
        # Low 4 bits of the descriptor = "attribute bits per pixel".
        return self.descriptor & 0x0F

    @property
    def top_down(self) -> bool:
        # Bit 5 set = first row is the top row. ETL flips such images itself
        # (the "bk0101024" fix in tr_image_tga.c), so this is only info.
        return bool(self.descriptor & 0x20)

    @property
    def has_alpha(self) -> bool:
        return self.pixel_size == 32

    def add(self, level: str, msg: str) -> None:
        self.issues.append((level, msg))

    def count(self, level: str) -> int:
        return sum(1 for lvl, _ in self.issues if lvl == level)


def is_pow2(n: int) -> bool:
    """True for 1, 2, 4, 8, ...; the renderer resamples everything else."""
    return n > 0 and (n & (n - 1)) == 0


def read_input(spec: str) -> Tuple[str, bytes]:
    """Read a file from disk or from ``archive.pk3:inner/path``.

    Why the pk3 syntax: comparing your asset with a stock one should not need
    an extracted copy of the game data lying around (and risk ending up in a
    commit). The inner path is matched case-insensitively, as the game does
    for files inside pk3s (FS_FilenameCompare in files.c).
    """
    if not os.path.exists(spec) and ":" in spec:
        archive, _, inner = spec.rpartition(":")
        # "C:\file.tga" on Windows has a colon too; only treat it as an
        # archive reference when the left part really is a file.
        if os.path.isfile(archive) and inner:
            with zipfile.ZipFile(archive) as zf:
                wanted = inner.replace("\\", "/").lower()
                for zi in zf.infolist():
                    if zi.filename.lower() == wanted:
                        return f"{zi.filename} ({os.path.basename(archive)})", zf.read(zi)
            raise FileNotFoundError(f"{inner} not found in {archive}")
    with open(spec, "rb") as fh:
        return spec, fh.read()


def _decode_alpha(info: TgaInfo, data: bytes, offset: int) -> None:
    """Walk the pixel data, check it is complete, and record alpha range.

    For RLE this is the only way to find a stream that is truncated or
    overruns the image: the header cannot tell. We keep only the alpha
    min/max, not the image, so even a 2048x2048 file needs little memory.
    """
    bpp = info.pixel_size // 8
    total = info.width * info.height
    end = len(data)
    amin, amax = 255, 0
    track_alpha = bpp == 4

    if not info.rle:
        need = total * bpp
        if offset + need > end:
            info.add(ERROR, f"pixel data truncated: need {need} bytes, file has {end - offset}"
                     " (the game refuses the file: 'file truncated')")
            return
        if track_alpha:
            alphas = data[offset + 3: offset + need: 4]
            amin, amax = min(alphas), max(alphas)
    else:
        done = 0
        pos = offset
        while done < total:
            if pos >= end:
                info.add(ERROR, f"RLE stream ends after {done} of {total} pixels"
                         " (the game refuses the file: 'file truncated')")
                return
            header = data[pos]
            pos += 1
            count = (header & 0x7F) + 1
            if header & 0x80:  # run-length packet: one pixel repeated
                if pos + bpp > end:
                    info.add(ERROR, "RLE run packet cut off at end of file")
                    return
                if track_alpha:
                    a = data[pos + 3]
                    amin, amax = min(amin, a), max(amax, a)
                pos += bpp
            else:  # raw packet: count literal pixels
                if pos + count * bpp > end:
                    info.add(ERROR, "RLE raw packet cut off at end of file")
                    return
                if track_alpha:
                    alphas = data[pos + 3: pos + count * bpp: 4]
                    amin, amax = min(amin, min(alphas)), max(amax, max(alphas))
                pos += count * bpp
            done += count
        if done > total:
            # ETL clamps this, but the last packet then spills past the image;
            # some encoders do this and other tools choke on it.
            info.add(WARN, f"RLE stream encodes {done} pixels for a {total}-pixel image")
    if track_alpha:
        info.alpha_min, info.alpha_max = amin, amax


def parse_tga(name: str, data: bytes) -> TgaInfo:
    """Parse header + pixels of a TGA and run the engine-side checks."""
    info = TgaInfo(name=name, size_bytes=len(data))
    if len(data) < 18:
        info.add(ERROR, "file shorter than the 18-byte TGA header")
        return info
    (info.id_length, info.colormap_type, info.image_type, _cm_first, _cm_len,
     _cm_bits, _x0, _y0, info.width, info.height, info.pixel_size,
     info.descriptor) = struct.unpack("<BBBHHBHHHHBB", data[:18])

    tname = TYPE_NAMES.get(info.image_type, f"unknown type {info.image_type}")
    if info.image_type not in LOADABLE_TYPES:
        info.add(ERROR, f"image type {info.image_type} ({tname}) is not loaded by ET: Legacy;"
                 " save as 24/32-bit true colour")
    if info.colormap_type != 0:
        info.add(ERROR, "file has a colour map (palette); ET: Legacy refuses it")
    if info.image_type in (2, 10) and info.pixel_size not in (24, 32):
        info.add(ERROR, f"{info.pixel_size}-bit true colour is not supported; use 24 or 32 bit")
    if info.image_type == 3 and info.pixel_size != 8:
        info.add(ERROR, f"{info.pixel_size}-bit grey is not supported; use 8-bit grey or 24/32-bit")
    if info.width == 0 or info.height == 0:
        info.add(ERROR, "width or height is 0")
    if info.count(ERROR):
        return info

    if not (is_pow2(info.width) and is_pow2(info.height)):
        info.add(WARN, f"{info.width}x{info.height} is not a power of two; the renderer"
                 " resamples it up to the next power of two (blurry, more memory)")
    if info.rle:
        info.add(WARN, "RLE compressed: loads in ET: Legacy, but save uncompressed to be safe"
                 " with older tools and viewers")
    if info.pixel_size == 32 and info.alpha_bits not in (0, 8):
        info.add(WARN, f"32-bit image declares {info.alpha_bits} alpha bits (expected 8)")
    if info.pixel_size == 32 and info.alpha_bits == 0:
        info.add(WARN, "32-bit image declares 0 alpha bits; the game still uses the 4th byte as"
                 " alpha, but some editors drop it on re-open")
    if info.pixel_size == 24 and info.alpha_bits:
        info.add(WARN, f"24-bit image declares {info.alpha_bits} alpha bits; there is no alpha byte")

    _decode_alpha(info, data, 18 + info.id_length)
    if info.has_alpha and info.alpha_min == 255:
        info.add(INFO, "32-bit but every pixel is fully opaque; 24-bit would be smaller")
    return info


def apply_rules(info: TgaInfo, need_alpha: bool = False, size: Optional[Tuple[int, int]] = None,
                max_side: int = DEFAULT_MAX_SIDE) -> None:
    """Rules that depend on what the texture is used for."""
    if info.count(ERROR):
        return
    if need_alpha and not info.has_alpha:
        info.add(ERROR, f"needs an alpha channel (32 bit), file is {info.pixel_size} bit")
    if size and (info.width, info.height) != size:
        info.add(ERROR, f"size {info.width}x{info.height}, expected {size[0]}x{size[1]}")
    if max(info.width, info.height) > max_side:
        info.add(WARN, f"{info.width}x{info.height} is larger than {max_side} px")


# Venom rules from the asset wishlist §3.3 (HUD icons 128x64 with alpha,
# limbo card 256x128, skins power of two, 512 for first person). Keys are
# lower-case file names; see venom_rules().
VENOM_TGA_RULES = {
    "iconw_venom.tga": dict(need_alpha=True, size=(128, 64)),
    "iconw_venom_1_select.tga": dict(need_alpha=True, size=(128, 64)),
    "venom_card.tga": dict(need_alpha=True, size=(256, 128)),
}


def venom_rules(info: TgaInfo, path: str) -> None:
    """Apply the Venom rules that fit this file name."""
    clean = path.split(" (")[0].replace("\\", "/").lower()
    base = os.path.basename(clean)
    if base in VENOM_TGA_RULES:
        apply_rules(info, **VENOM_TGA_RULES[base])
    elif "models/weapons2/venom/" in clean or base.startswith(("venom", "v_venom")):
        # Model skins: power of two is already checked; the wishlist asks for
        # 512x512 first person, 256x256 is enough for the world model.
        apply_rules(info, max_side=512)
    else:
        info.add(WARN, "not a file name from the Venom asset list (wishlist §3.3)")


def describe(info: TgaInfo) -> List[str]:
    """Human-readable summary lines (no issues)."""
    lines = [f"== {info.name} =="]
    if info.width:
        tname = TYPE_NAMES.get(info.image_type, f"type {info.image_type}")
        lines.append(f"size:      {info.width}x{info.height}"
                     f" ({'power of two' if is_pow2(info.width) and is_pow2(info.height) else 'NOT power of two'})")
        lines.append(f"format:    {info.pixel_size}-bit, {tname}{', RLE' if info.rle else ''}")
        if info.has_alpha and info.alpha_min is not None:
            lines.append(f"alpha:     yes ({info.alpha_bits} bits declared, values {info.alpha_min}..{info.alpha_max})")
        else:
            lines.append(f"alpha:     {'yes' if info.has_alpha else 'no'}")
        lines.append(f"origin:    {'top-left' if info.top_down else 'bottom-left'}")
    lines.append(f"file size: {info.size_bytes} bytes")
    return lines


def report(info: TgaInfo, out=None) -> None:
    # Resolve stdout at call time (not as a default argument) so callers and
    # tests can redirect it.
    out = out or sys.stdout
    for line in describe(info):
        print(line, file=out)
    for level, msg in info.issues:
        print(f"  {level}: {msg}", file=out)
    e, w = info.count(ERROR), info.count(WARN)
    print(f"result:    {'FAIL' if e else 'OK'} ({e} errors, {w} warnings)", file=out)


def _parse_size(text: str) -> Tuple[int, int]:
    try:
        w, h = text.lower().split("x")
        return int(w), int(h)
    except ValueError:
        raise argparse.ArgumentTypeError(f"size must look like 128x64, got {text!r}")


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Check TGA textures against the ET: Legacy loader rules.")
    ap.add_argument("files", nargs="+", help="file.tga or archive.pk3:path/inside.tga")
    ap.add_argument("--need-alpha", action="store_true", help="fail if the image has no alpha channel")
    ap.add_argument("--size", type=_parse_size, help="required size, e.g. 128x64")
    ap.add_argument("--max-size", type=int, default=DEFAULT_MAX_SIDE, help="warn above this many px per side")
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
        info = parse_tga(name, data)
        if args.venom:
            venom_rules(info, name)
        else:
            apply_rules(info, args.need_alpha, args.size, args.max_size)
        report(info)
        if info.count(ERROR) or (args.strict and info.count(WARN)):
            rc = max(rc, 1)
    return rc


if __name__ == "__main__":
    sys.exit(main())
