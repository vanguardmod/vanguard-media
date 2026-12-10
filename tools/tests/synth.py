# SPDX-License-Identifier: MIT
# Copyright (c) 2026 VanguardMod
"""Builders for tiny synthetic MD3, TGA and WAV files used by the tests.

Why synthetic: the tests must run in CI and on any contributor's machine
without game data, and no stock or third-party asset may ever be committed to
this repository. Each builder writes exactly the bytes the game would read, so
the checkers are tested against the real on-disk format.
"""

from __future__ import annotations

import math
import struct
from typing import Iterable, List, Optional, Sequence, Tuple

IDENTITY = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))

Vec = Tuple[float, float, float]


def cube(size: float = 8.0, center: Vec = (0.0, 0.0, 0.0)):
    """8 corners and 12 triangles of an axis-aligned cube."""
    h = size / 2
    cx, cy, cz = center
    verts = [(cx + x * h, cy + y * h, cz + z * h)
             for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    tris = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1),
            (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]
    return verts, tris


def strip(n_tris: int, length: float = 40.0):
    """A flat strip with exactly n_tris triangles (for budget tests)."""
    cols = n_tris // 2 + 1
    verts = []
    for i in range(cols):
        x = length * i / max(cols - 1, 1)
        verts += [(x, -1.0, 0.0), (x, 1.0, 0.0)]
    tris = []
    for i in range(cols - 1):
        a, b, c, d = 2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 3
        tris += [(a, c, b), (b, c, d)]
    if n_tris % 2:
        tris.append((0, 2, 1))
    return verts, tris[:n_tris]


def _name(text: str, size: int) -> bytes:
    raw = text.encode("latin-1")[: size - 1]
    return raw + b"\0" * (size - len(raw))


def md3(surfaces: Sequence[Tuple[str, Sequence[Vec], Sequence[Tuple[int, int, int]], Sequence[str]]] = (),
        tags: Sequence[Tuple[str, Vec, Sequence[Vec]]] = (),
        frames: int = 1,
        version: int = 15,
        ident: bytes = b"IDP3",
        bounds: Optional[Tuple[Vec, Vec]] = None,
        name: str = "synthetic") -> bytes:
    """Build an MD3 (all frames identical). ``bounds`` overrides the frame
    header bounds, so a test can write deliberately wrong ones."""
    all_v = [v for s in surfaces for v in s[1]]
    if bounds is None:
        if all_v:
            bounds = (tuple(min(v[i] for v in all_v) for i in range(3)),
                      tuple(max(v[i] for v in all_v) for i in range(3)))
        else:
            bounds = ((0.0, 0.0, 0.0), (0.0, 0.0, 0.0))
    radius = max((math.sqrt(sum(c * c for c in v)) for v in all_v), default=0.0)

    frame_blob = b"".join(struct.pack("<3f3f3ff16s", *bounds[0], *bounds[1], 0, 0, 0, radius,
                                      _name(f"frame{f}", 16)) for f in range(frames))
    tag_blob = b"".join(struct.pack("<64s3f9f", _name(t[0], 64), *t[1], *[c for row in t[2] for c in row])
                        for _f in range(frames) for t in tags)
    surf_blobs: List[bytes] = []
    for sname, verts, tris, shaders in surfaces:
        hdr = 108
        ofs_sh = hdr
        ofs_tri = ofs_sh + 68 * len(shaders)
        ofs_st = ofs_tri + 12 * len(tris)
        ofs_xyz = ofs_st + 8 * len(verts)
        ofs_end = ofs_xyz + 8 * len(verts) * frames
        body = b"".join(struct.pack("<64si", _name(sh, 64), 0) for sh in shaders)
        body += b"".join(struct.pack("<3i", *t) for t in tris)
        body += b"".join(struct.pack("<2f", 0.0, 0.0) for _v in verts)
        xyz = b"".join(struct.pack("<3hh", *(max(-32768, min(32767, int(round(c * 64)))) for c in v), 0)
                       for v in verts)
        body += xyz * frames
        surf_blobs.append(struct.pack("<4s64siiiiiiiiii", b"IDP3", _name(sname, 64), 0, frames, len(shaders),
                                      len(verts), len(tris), ofs_tri, ofs_sh, ofs_st, ofs_xyz, ofs_end) + body)
    ofs_frames = 108
    ofs_tags = ofs_frames + len(frame_blob)
    ofs_surfs = ofs_tags + len(tag_blob)
    ofs_end = ofs_surfs + sum(len(b) for b in surf_blobs)
    header = struct.pack("<4si64siiiiiiiii", ident, version, _name(name, 64), 0, frames, len(tags),
                         len(surfaces), 0, ofs_frames, ofs_tags, ofs_surfs, ofs_end)
    return header + frame_blob + tag_blob + b"".join(surf_blobs)


def tga(width: int, height: int, bits: int = 24, rle: bool = False, alpha: int = 255,
        image_type: Optional[int] = None, colormap: int = 0, alpha_bits: Optional[int] = None,
        truncate: int = 0, top_down: bool = False) -> bytes:
    """Build a TGA filled with one colour. ``truncate`` cuts bytes off the end
    to simulate a broken file."""
    bpp = bits // 8
    if image_type is None:
        image_type = 10 if rle else 2
    if alpha_bits is None:
        alpha_bits = 8 if bits == 32 else 0
    desc = alpha_bits | (0x20 if top_down else 0)
    header = struct.pack("<BBBHHBHHHHBB", 0, colormap, image_type, 0, 0, 0, 0, 0, width, height, bits, desc)
    pixel = bytes([10, 20, 30, alpha][:bpp]) if bpp >= 3 else bytes([0] * max(bpp, 1))
    total = width * height
    if image_type in (9, 10, 11):
        data = bytearray()
        left = total
        while left:
            n = min(left, 128)
            data += bytes([0x80 | (n - 1)]) + pixel
            left -= n
        body = bytes(data)
    else:
        body = pixel * total
    out = header + body
    return out[:-truncate] if truncate else out


def wav(seconds: float = 0.6, rate: int = 22050, channels: int = 1, bits: int = 16,
        fmt_tag: int = 1, freq: float = 441.0, phase: float = 0.0, smpl: bool = False,
        extensible: bool = False) -> bytes:
    """Build a WAV with a sine tone. With freq a multiple of rate/frames the
    tone loops seamlessly; ``phase`` lets a test start it elsewhere."""
    frames = int(round(seconds * rate))
    width = bits // 8
    samples = bytearray()
    full = (1 << (bits - 1)) - 1
    for i in range(frames):
        v = int(full * 0.5 * math.sin(phase + 2 * math.pi * freq * i / rate))
        if bits == 8:
            one = bytes([(v + 128) & 0xFF])  # 8-bit WAV is unsigned
        elif fmt_tag == 3:
            one = struct.pack("<f", v / full)
        else:
            one = v.to_bytes(width, "little", signed=True)
        samples += one * channels
    block = width * channels
    if extensible:
        fmt = struct.pack("<HHIIHH", 0xFFFE, channels, rate, rate * block, block, bits)
        guid = struct.pack("<H", fmt_tag) + b"\x00\x00\x00\x00\x10\x00\x80\x00\x00\xaa\x00\x38\x9b\x71"
        fmt += struct.pack("<HHI", 22, bits, 0) + guid
    else:
        fmt = struct.pack("<HHIIHH", fmt_tag, channels, rate, rate * block, block, bits)
    chunks = b"fmt " + struct.pack("<I", len(fmt)) + fmt
    if smpl:
        body = b"\0" * 36
        chunks += b"smpl" + struct.pack("<I", len(body)) + body
    chunks += b"data" + struct.pack("<I", len(samples)) + bytes(samples)
    if len(samples) & 1:
        chunks += b"\0"
    return b"RIFF" + struct.pack("<I", 4 + len(chunks)) + b"WAVE" + chunks


def write_tree(root: str, files: Iterable[Tuple[str, bytes]]) -> None:
    import os
    for rel, data in files:
        full = os.path.join(root, *rel.split("/"))
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "wb") as fh:
            fh.write(data)
