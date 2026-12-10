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
"""md3check - inspect an MD3 model and check it against the ET: Legacy rules.

Why this exists: an exporter can write an MD3 that opens fine in a viewer but
misbehaves in the game - a tag named "Tag_Barrel" (the engine compares tag
names case-sensitively), a shader path pointing at the artist's hard disk, a
surface with too many vertices (the renderer drops the model), frame bounds
that do not match the mesh (the model vanishes at screen edges). This script
prints what is really inside the file and flags those problems before the
model goes into a pk3.

The format and limits follow the ETLegacy 2.83 source (src/qcommon/qfiles.h,
src/renderer/tr_model.c, R_LoadMD3 / R_GetTag); the Venom rules follow the
asset wishlist §3.3 and the VanguardMod code (src/game/bg_vg_venom.c,
src/cgame/cg_vg_venom.c, etmain/weapons/venom.weap).

Standard library only (Python 3.9+), so it runs anywhere without installs.

Usage:
    md3check.py MODEL.md3 [MODEL.md3 ...]
    md3check.py --require-tags tag_barrel,tag_flash MODEL.md3
    md3check.py --venom models/weapons2/venom/v_venom.md3
    md3check.py --venom path/to/mod-root-or.pk3      (whole Venom checklist)
    md3check.py "/path/pak0.pk3:models/multiplayer/mg42/v_mg42.md3"

Exit codes: 0 = OK, 1 = a check failed (errors, missing --require-tags, or
warnings with --strict), 2 = usage error or unreadable file.
"""

from __future__ import annotations

import argparse
import math
import os
import struct
import sys
import zipfile
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

# Sibling modules (same folder) for the TGA/WAV parts of the Venom checklist.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tgacheck  # noqa: E402
import wavcheck  # noqa: E402

ERROR = "ERROR"
WARN = "WARN"
INFO = "INFO"

# --- Format constants (src/qcommon/qfiles.h) --------------------------------
MD3_IDENT = b"IDP3"
MD3_VERSION = 15
MAX_QPATH = 64            # name fields are char[64], NUL-terminated
MD3_XYZ_SCALE = 1.0 / 64  # vertices are int16 in 1/64 unit steps
HEADER = struct.Struct("<4si64siiiiiiiii")       # 108 bytes
FRAME = struct.Struct("<3f3f3ff16s")              # 56 bytes
TAG = struct.Struct("<64s3f9f")                   # 112 bytes
SURFACE = struct.Struct("<4s64siiiiiiiiii")       # 108 bytes
SHADER = struct.Struct("<64si")                   # 68 bytes

# --- Engine limits ----------------------------------------------------------
# ETL raised SHADER_MAX_VERTEXES to 10000 and drops (Ren_Drop) any model with a
# bigger surface. The original ET 2.60b renderer stopped at 1025, and so do
# many old tools; staying under 1000 per surface keeps a model portable.
ETL_MAX_SURF_VERTS = 10000
ETL_MAX_SURF_TRIS = 6 * ETL_MAX_SURF_VERTS // 3
PORTABLE_SURF_VERTS = 1000
# int16 * 1/64 means coordinates must stay inside +-512 units; exporters clamp
# silently, so a vertex at the limit usually means the model was too big.
COORD_LIMIT = 32767 * MD3_XYZ_SCALE
# 1 game unit is roughly 1 inch: the standing player box is 72 units tall
# (bg_pmove playerMins z -24 .. playerMaxs z 48), about 1.8 m.
INCH_CM = 2.54


@dataclass
class Tag:
    name: str
    origin: Tuple[float, float, float]
    axis: Tuple[Tuple[float, float, float], ...]  # forward(+X), left(+Y), up(+Z)


@dataclass
class Surface:
    name: str
    raw_name: str
    num_frames: int
    num_verts: int
    num_tris: int
    shaders: List[str]
    degenerate: int = 0
    bad_indices: int = 0
    # Frame-0 vertex bounds of this surface (None if no vertices).
    vmin: Optional[Tuple[float, float, float]] = None
    vmax: Optional[Tuple[float, float, float]] = None
    at_limit: int = 0


@dataclass
class Frame:
    name: str
    mins: Tuple[float, float, float]
    maxs: Tuple[float, float, float]
    origin: Tuple[float, float, float]
    radius: float


@dataclass
class Md3:
    path: str
    size_bytes: int
    version: int = 0
    name: str = ""
    flags: int = 0
    frames: List[Frame] = field(default_factory=list)
    tags: List[List[Tag]] = field(default_factory=list)  # [frame][tag]
    surfaces: List[Surface] = field(default_factory=list)
    issues: List[Tuple[str, str]] = field(default_factory=list)

    def add(self, level: str, msg: str) -> None:
        self.issues.append((level, msg))

    def count(self, level: str) -> int:
        return sum(1 for lvl, _ in self.issues if lvl == level)

    @property
    def tag_names(self) -> List[str]:
        return [t.name for t in self.tags[0]] if self.tags else []

    def tag(self, name: str, frame: int = 0) -> Optional[Tag]:
        for t in (self.tags[frame] if self.tags else []):
            if t.name == name:
                return t
        return None

    @property
    def num_tris(self) -> int:
        return sum(s.num_tris for s in self.surfaces)

    @property
    def num_verts(self) -> int:
        return sum(s.num_verts for s in self.surfaces)

    def bounds(self) -> Optional[Tuple[Tuple[float, ...], Tuple[float, ...]]]:
        """Frame-0 bounds over all vertices (what you see in game)."""
        mins = [s.vmin for s in self.surfaces if s.vmin]
        maxs = [s.vmax for s in self.surfaces if s.vmax]
        if not mins:
            return None
        return (tuple(min(v[i] for v in mins) for i in range(3)),
                tuple(max(v[i] for v in maxs) for i in range(3)))


def _cstr(raw: bytes) -> str:
    """NUL-terminated char[] -> str. latin-1 never fails on odd bytes."""
    return raw.split(b"\0", 1)[0].decode("latin-1")


def _in_range(md3: Md3, what: str, ofs: int, length: int, end: int) -> bool:
    if ofs < 0 or length < 0 or ofs + length > end:
        md3.add(ERROR, f"{what} lies outside the file (offset {ofs}, {length} bytes, file {end})"
                " - truncated or corrupt")
        return False
    return True


def parse_md3(path: str, data: bytes) -> Md3:
    """Parse an MD3 and run the format/engine checks that need no context."""
    md3 = Md3(path=path, size_bytes=len(data))
    if len(data) < HEADER.size:
        md3.add(ERROR, "file shorter than the MD3 header")
        return md3
    (ident, md3.version, name, md3.flags, n_frames, n_tags, n_surfs, _n_skins,
     ofs_frames, ofs_tags, ofs_surfs, ofs_end) = HEADER.unpack_from(data, 0)
    md3.name = _cstr(name)
    if ident != MD3_IDENT:
        hint = " (this is an MDC - ET's compressed format; export MD3)" if ident == b"IDPC" else ""
        md3.add(ERROR, f"not an MD3: ident {ident!r}{hint}")
        return md3
    if md3.version != MD3_VERSION:
        # R_LoadMD3 refuses any other version.
        md3.add(ERROR, f"version {md3.version}, the game only loads version {MD3_VERSION}")
        return md3
    if n_frames < 1:
        md3.add(ERROR, "no frames; the game refuses the model")
        return md3
    if ofs_end != len(data):
        md3.add(WARN, f"header says the file is {ofs_end} bytes, it is {len(data)}")
    end = len(data)

    # Frames
    if _in_range(md3, "frame table", ofs_frames, n_frames * FRAME.size, end):
        for i in range(n_frames):
            v = FRAME.unpack_from(data, ofs_frames + i * FRAME.size)
            md3.frames.append(Frame(_cstr(v[10]), v[0:3], v[3:6], v[6:9], v[9]))

    # Tags: stored frame by frame, n_tags each.
    if n_tags and _in_range(md3, "tag table", ofs_tags, n_frames * n_tags * TAG.size, end):
        for f in range(n_frames):
            row = []
            for t in range(n_tags):
                v = TAG.unpack_from(data, ofs_tags + (f * n_tags + t) * TAG.size)
                row.append(Tag(_cstr(v[0]), v[1:4], (v[4:7], v[7:10], v[10:13])))
            md3.tags.append(row)

    # Surfaces: a chained list, each one says where the next starts (ofsEnd).
    pos = ofs_surfs
    for s in range(n_surfs):
        if not _in_range(md3, f"surface {s}", pos, SURFACE.size, end):
            break
        (sid, sname, _sflags, s_frames, s_shaders, s_verts, s_tris, ofs_tri, ofs_sh,
         _ofs_st, ofs_xyz, s_end) = SURFACE.unpack_from(data, pos)
        if sid != MD3_IDENT:
            md3.add(ERROR, f"surface {s} has ident {sid!r}, expected {MD3_IDENT!r}")
            break
        raw = _cstr(sname)
        # R_LoadMD3 lower-cases the name and cuts a trailing "_x" (a q3data
        # crutch); skins match on the result, so show what the game sees.
        game_name = raw.lower()
        if len(game_name) > 2 and game_name[-2] == "_":
            game_name = game_name[:-2]
        shaders = []
        if _in_range(md3, f"surface {raw!r} shaders", pos + ofs_sh, s_shaders * SHADER.size, end):
            for k in range(s_shaders):
                shaders.append(_cstr(SHADER.unpack_from(data, pos + ofs_sh + k * SHADER.size)[0]))
        surf = Surface(game_name, raw, s_frames, s_verts, s_tris, shaders)
        md3.surfaces.append(surf)

        if s_frames != n_frames:
            md3.add(ERROR, f"surface {raw!r} has {s_frames} frames, model has {n_frames}")
        if _in_range(md3, f"surface {raw!r} triangles", pos + ofs_tri, s_tris * 12, end):
            idx = struct.unpack_from(f"<{s_tris * 3}i", data, pos + ofs_tri)
            for t in range(s_tris):
                a, b, c = idx[3 * t: 3 * t + 3]
                if not (0 <= a < s_verts and 0 <= b < s_verts and 0 <= c < s_verts):
                    surf.bad_indices += 1
                elif a == b or b == c or a == c:
                    surf.degenerate += 1
        if s_verts and _in_range(md3, f"surface {raw!r} vertices", pos + ofs_xyz,
                                 s_frames * s_verts * 8, end):
            # Frame 0 only: weapon models are static and frame 0 is what the
            # game shows for them; the frame header bounds cover the rest.
            xyz = struct.unpack_from(f"<{s_verts * 4}h", data, pos + ofs_xyz)
            xs, ys, zs = xyz[0::4], xyz[1::4], xyz[2::4]
            surf.vmin = (min(xs) * MD3_XYZ_SCALE, min(ys) * MD3_XYZ_SCALE, min(zs) * MD3_XYZ_SCALE)
            surf.vmax = (max(xs) * MD3_XYZ_SCALE, max(ys) * MD3_XYZ_SCALE, max(zs) * MD3_XYZ_SCALE)
            surf.at_limit = sum(1 for v in xs + ys + zs if v in (32767, -32768))
        if s_end <= 0:
            md3.add(ERROR, f"surface {raw!r} has a bad end offset {s_end}")
            break
        pos += s_end

    _generic_checks(md3)
    return md3


# Tolerance for "orthonormal". Exporters write floats with some rounding; in
# the stock ET pak0 95 % of all tags deviate by less than 0.035, so 0.05 only
# catches real scale/skew (a scaled parent object in the modelling tool).
AXIS_TOLERANCE = 0.05


def _axis_ok(axis) -> Tuple[bool, bool]:
    """(finite, orthonormal) for a 3x3 tag axis."""
    flat = [c for row in axis for c in row]
    if not all(math.isfinite(c) for c in flat):
        return False, False
    for i in range(3):
        if abs(math.sqrt(sum(c * c for c in axis[i])) - 1.0) > AXIS_TOLERANCE:
            return True, False
        for j in range(i + 1, 3):
            if abs(sum(axis[i][k] * axis[j][k] for k in range(3))) > AXIS_TOLERANCE:
                return True, False
    return True, True


def _generic_checks(md3: Md3) -> None:
    """Checks that apply to every MD3 the game loads."""
    if not md3.surfaces:
        md3.add(WARN, "no surfaces (only tags) - fine for a hand/tag model, wrong for a weapon")
    for s in md3.surfaces:
        if s.num_verts > ETL_MAX_SURF_VERTS or s.num_tris > ETL_MAX_SURF_TRIS:
            md3.add(ERROR, f"surface {s.raw_name!r}: {s.num_verts} vertices / {s.num_tris} triangles;"
                    f" ET: Legacy drops models above {ETL_MAX_SURF_VERTS} vertices per surface")
        elif s.num_verts > PORTABLE_SURF_VERTS:
            md3.add(WARN, f"surface {s.raw_name!r}: {s.num_verts} vertices; over {PORTABLE_SURF_VERTS}"
                    " the original ET 2.60b renderer and old tools refuse it - split the surface")
        if s.bad_indices:
            md3.add(ERROR, f"surface {s.raw_name!r}: {s.bad_indices} triangles index missing vertices")
        if s.degenerate:
            md3.add(WARN, f"surface {s.raw_name!r}: {s.degenerate} degenerate triangles (two equal corners)")
        if s.at_limit:
            md3.add(WARN, f"surface {s.raw_name!r}: {s.at_limit} coordinates sit at the +-{COORD_LIMIT:.0f}"
                    " unit limit - the exporter probably clamped a too-large model")
        if s.raw_name != s.name and s.raw_name.lower() != s.name:
            md3.add(INFO, f"surface {s.raw_name!r} is seen as {s.name!r} by the game"
                    " (trailing _x is cut); matters only for .skin files")
        if not s.shaders or not any(s.shaders):
            md3.add(WARN, f"surface {s.raw_name!r} has no shader; it will draw with the default"
                    " (grey/checker) shader unless a .skin assigns one")
        for sh in s.shaders:
            if not sh:
                continue
            if len(sh) > 1 and sh[1] == ":":
                md3.add(ERROR, f"shader {sh!r} is a disk path; it must be a game path such as"
                        " models/weapons2/venom/venom.tga")
            elif sh[0] in "/\\":
                # FS_FOpenFileRead drops one leading slash ("qpaths are not
                # supposed to have a leading slash"), so it loads, but it is
                # usually an exporter writing a path relative to the wrong root.
                md3.add(WARN, f"shader {sh!r} starts with a slash; the game strips it,"
                        " but write models/... without it")
            elif "\\" in sh:
                # The game maps \ to / when it looks up files (FS_HashFileName,
                # FS_FilenameCompare), and some stock models use it, but tools
                # and Linux folders do not; write forward slashes.
                md3.add(WARN, f"shader {sh!r} uses backslashes; the game accepts them,"
                        " but write forward slashes")
            if sh != sh.lower():
                md3.add(WARN, f"shader {sh!r} has upper-case letters; keep game paths lower-case"
                        " (Linux servers/clients are case-sensitive outside pk3s)")
            if len(sh) >= MAX_QPATH - 1:
                md3.add(WARN, f"shader {sh!r} is {len(sh)} characters; the field holds 63")
    seen = set()
    for t in (md3.tags[0] if md3.tags else []):
        if t.name in seen:
            md3.add(WARN, f"tag {t.name!r} exists twice; the game uses the first one")
        seen.add(t.name)
        if t.name != t.name.lower():
            md3.add(WARN, f"tag {t.name!r} has upper-case letters; the game compares tag names"
                    " case-sensitively (all stock tags are lower-case)")
        if not t.name.startswith("tag_"):
            md3.add(WARN, f"tag {t.name!r} does not start with 'tag_'")
    # One message per tag, not per frame: an animated hand model has hundreds
    # of frames and the same exporter problem shows up in many of them.
    broken: Dict[str, List[int]] = {}
    skewed: Dict[str, List[int]] = {}
    for f, row in enumerate(md3.tags):
        for t in row:
            finite, ortho = _axis_ok(t.axis)
            if not finite or not all(math.isfinite(c) for c in t.origin):
                broken.setdefault(t.name, []).append(f)
            elif not ortho:
                skewed.setdefault(t.name, []).append(f)
    for name, frames in broken.items():
        md3.add(ERROR, f"tag {name!r}: NaN/infinite values in {_frames(frames)}")
    for name, frames in skewed.items():
        md3.add(WARN, f"tag {name!r}: axis is not orthonormal in {_frames(frames)} (scaled or"
                " skewed parent object? apply scale before export)")
    b = md3.bounds()
    if b and md3.frames:
        fr = md3.frames[0]
        slack = 1.0
        if any(b[0][i] < fr.mins[i] - slack or b[1][i] > fr.maxs[i] + slack for i in range(3)):
            md3.add(WARN, "frame 0 bounds in the header do not enclose the mesh; the model can"
                    " vanish at screen edges (culling) - re-export")


def _frames(frames: List[int]) -> str:
    if len(frames) == 1:
        return f"frame {frames[0]}"
    return f"{len(frames)} frames (first {frames[0]})"


def check_required_tags(md3: Md3, names: Iterable[str]) -> List[str]:
    """Return the required tag names the model lacks (exact, case-sensitive
    match, like R_GetTag) and record an error for each."""
    missing = [n for n in names if n and md3.tag(n) is None]
    for n in missing:
        near = [t for t in md3.tag_names if t.lower() == n.lower()]
        hint = f" (found {near[0]!r}: wrong case)" if near else ""
        md3.add(ERROR, f"required tag {n!r} is missing{hint}")
    return missing


# --- Venom rules ------------------------------------------------------------
# Asset contract, kept in the same order as vg_venom_assets[] in
# src/game/bg_vg_venom.c. "required": the weapon stays off without it;
# "optional": used when present; "reserved": named now, not loaded today;
# "via models": loaded because an MD3 shader points at it.
VENOM_CONTRACT: Sequence[Tuple[str, str, str]] = (
    ("models/weapons2/venom/v_venom.md3", "required", "first-person model, with tag_barrel"),
    ("models/weapons2/venom/venom.md3", "required", "world model, with tag_barrel"),
    ("sound/weapons/venom/venom_spinup.wav", "required", "barrels spin up"),
    ("sound/weapons/venom/venom_fire.wav", "required", "firing loop"),
    ("sound/weapons/venom/venom_spindown.wav", "required", "barrels spin down"),
    ("sound/weapons/venom/venom_reload.wav", "required", "reload"),
    ("icons/iconw_venom.tga", "required", "HUD / kill feed icon, 128x64 alpha"),
    ("icons/iconw_venom_1_select.tga", "required", "weapon selection icon, 128x64 alpha"),
    ("models/weapons2/venom/v_venom_barrel.md3", "optional", "first-person rotating barrels"),
    ("models/weapons2/venom/venom_barrel.md3", "optional", "world rotating barrels"),
    ("sound/weapons/venom/venom_fire_far.wav", "optional", "distant firing loop"),
    ("sound/weapons/venom/venom_empty.wav", "optional", "empty click"),
    ("models/weapons2/venom/venom.tga", "via models", "skin texture"),
    ("models/weapons2/venom/venom_pickup.md3", "reserved", "pickup model (no map item)"),
    ("sound/weapons/venom/venom_pickup.wav", "reserved", "pickup sound"),
    ("gfx/limbo/venom_card.tga", "reserved", "limbo card, 256x128"),
    ("models/weapons2/venom/v_venom_hand.md3", "reserved", "own first-person hands"),
    ("models/weapons2/venom/weapon.cfg", "reserved", "animation table for own hands"),
)
VENOM_DIR = "models/weapons2/venom/"
# Triangle budgets from the wishlist ("ca."), so outside is a warning only.
VENOM_TRI_BUDGET = {"v_venom.md3": (1500, 3000), "venom.md3": (500, 1000)}


def venom_rules(md3: Md3, path: str) -> None:
    """Per-file Venom rules, picked by file name."""
    base = os.path.basename(path.split(" (")[0]).lower()
    if base in ("v_venom.md3", "venom.md3"):
        # cg_vg_venom.c puts the rotating barrels on tag_barrel and rolls them
        # around its +X axis; without it the weapon cannot be enabled.
        check_required_tags(md3, ["tag_barrel"])
        bar = md3.tag("tag_barrel")
        if bar and math.isfinite(bar.axis[0][0]) and bar.axis[0][0] < 0.7:
            md3.add(WARN, f"tag_barrel forward axis is {_v(bar.axis[0])}; the wishlist wants it"
                    " along the barrel, pointing forward (+X)")
        # Stock cgame (cg_weapons.c) puts the muzzle flash and the start of
        # the bullet tracer on the gun's tag_flash; without it both appear
        # at the model origin.
        if md3.tag("tag_flash") is None:
            md3.add(WARN, "no tag_flash: the muzzle flash and tracers will start at the model origin")
        lo, hi = VENOM_TRI_BUDGET[base]
        if not lo <= md3.num_tris <= hi:
            md3.add(WARN, f"{md3.num_tris} triangles; wishlist budget is about {lo}-{hi}")
        for s in md3.surfaces:
            for sh in s.shaders:
                if sh and not sh.lower().startswith(VENOM_DIR):
                    md3.add(WARN, f"shader {sh!r} is outside {VENOM_DIR}; the wishlist wants the"
                            " Venom textures there")
    elif base in ("v_venom_barrel.md3", "venom_barrel.md3"):
        # The code rolls this model around +X of tag_barrel, so the mesh must
        # be centred on the X axis or it wobbles while spinning.
        b = md3.bounds()
        if b:
            cy, cz = (b[0][1] + b[1][1]) / 2, (b[0][2] + b[1][2]) / 2
            if abs(cy) > 0.5 or abs(cz) > 0.5:
                md3.add(WARN, f"mesh centre is {cy:+.2f} Y / {cz:+.2f} Z off the X axis; the barrels"
                        " will wobble when they spin (origin must sit on the rotation axis)")
    elif base == "v_venom_hand.md3":
        md3.add(INFO, "reserved: only loaded if weapons/venom.weap is switched to own hands")
        check_required_tags(md3, ["tag_weapon"])
    elif base == "venom_pickup.md3":
        md3.add(INFO, "reserved: not loaded (the Venom has no map item)")
    else:
        md3.add(WARN, "not a model name from the Venom asset list (wishlist §3.3)")


def _v(vec) -> str:
    return "(" + ", ".join(f"{c:.2f}" for c in vec) + ")"


# --- Output -----------------------------------------------------------------
def describe(md3: Md3, all_frames: bool = False) -> List[str]:
    lines = [f"== {md3.path} =="]
    if not md3.version:
        return lines
    lines.append(f"MD3 v{md3.version}, internal name {md3.name!r}, {md3.size_bytes} bytes")
    lines.append(f"frames:    {len(md3.frames)}")
    for i, fr in enumerate(md3.frames if all_frames else md3.frames[:1]):
        lines.append(f"  frame {i} {fr.name!r}: min {_v(fr.mins)} max {_v(fr.maxs)} radius {fr.radius:.2f}")
    if len(md3.frames) > 1 and not all_frames:
        lines.append(f"  ... {len(md3.frames) - 1} more (--all-frames)")
    lines.append(f"tags:      {len(md3.tag_names)}" + ("" if not md3.tags else " (frame 0)"))
    for t in (md3.tags[0] if md3.tags else []):
        lines.append(f"  {t.name:<16} origin {_v(t.origin)} forward {_v(t.axis[0])} up {_v(t.axis[2])}")
    lines.append(f"surfaces:  {len(md3.surfaces)}")
    for s in md3.surfaces:
        lines.append(f"  {s.raw_name:<16} {s.num_verts:>5} verts {s.num_tris:>5} tris")
        for sh in s.shaders:
            lines.append(f"    shader {sh or '(empty)'}")
    lines.append(f"total:     {md3.num_tris} triangles, {md3.num_verts} vertices")
    b = md3.bounds()
    if b:
        size = tuple(b[1][i] - b[0][i] for i in range(3))
        lines.append(f"bounds:    min {_v(b[0])} max {_v(b[1])} (frame 0 mesh)")
        lines.append(f"size:      {size[0]:.1f} x {size[1]:.1f} x {size[2]:.1f} units"
                     f" (X x Y x Z, about {size[0] * INCH_CM:.0f} x {size[1] * INCH_CM:.0f}"
                     f" x {size[2] * INCH_CM:.0f} cm)")
    return lines


def report(md3: Md3, all_frames: bool = False, out=None) -> None:
    # Resolve stdout at call time (not as a default argument) so callers and
    # tests can redirect it.
    out = out or sys.stdout
    for line in describe(md3, all_frames):
        print(line, file=out)
    for level, msg in md3.issues:
        print(f"  {level}: {msg}", file=out)
    e, w = md3.count(ERROR), md3.count(WARN)
    print(f"result:    {'FAIL' if e else 'OK'} ({e} errors, {w} warnings)", file=out)


# --- Whole-checklist mode ---------------------------------------------------
class Tree:
    """A mod root: a folder (e.g. vanguard/etmain) or a pk3. Paths are matched
    case-insensitively like the game does inside pk3s; a case mismatch is
    still reported, because folders on Linux are case-sensitive."""

    def __init__(self, root: str):
        self.root = root
        self.files: Dict[str, str] = {}
        if os.path.isdir(root):
            for dp, _dn, fns in os.walk(root):
                for fn in fns:
                    rel = os.path.relpath(os.path.join(dp, fn), root).replace(os.sep, "/")
                    self.files[rel.lower()] = rel
            self._zip = None
        else:
            self._zip = zipfile.ZipFile(root)
            for zi in self._zip.infolist():
                if not zi.is_dir():
                    self.files[zi.filename.lower()] = zi.filename

    def close(self) -> None:
        # Windows cannot delete an open pk3, so always release the handle.
        if self._zip is not None:
            self._zip.close()

    def find(self, path: str) -> Optional[str]:
        return self.files.get(path.lower())

    def read(self, real: str) -> bytes:
        if self._zip is not None:
            return self._zip.read(real)
        with open(os.path.join(self.root, real), "rb") as fh:
            return fh.read()


def venom_checklist(root: str, out=None, strict: bool = False) -> int:
    """Check a whole mod root against the Venom contract; return exit code."""
    out = out or sys.stdout
    tree = Tree(root)
    try:
        return _venom_checklist(tree, root, out, strict)
    finally:
        tree.close()


def _venom_checklist(tree: Tree, root: str, out, strict: bool) -> int:
    errors = warnings = 0
    print(f"== Venom checklist: {root} ==", file=out)
    for path, status, what in VENOM_CONTRACT:
        real = tree.find(path)
        mark = "present" if real else "missing"
        print(f"  [{status:<10}] {mark:<7} {path}  ({what})", file=out)
        if real and real != path:
            print(f"      WARN: stored as {real!r}; use lower case exactly as listed", file=out)
            warnings += 1
        if not real and status == "required":
            print("      ERROR: required file missing - the Venom stays disabled", file=out)
            errors += 1
    # Detail checks for every file that is there. Textures the models point
    # at (e.g. venom_barrel.tga, wishlist "+ optional _barrel") are not in the
    # contract list, so they are collected on the way and checked afterwards.
    contract_paths = {p.lower() for p, _s, _w in VENOM_CONTRACT}
    skins: List[str] = []
    for path, status, _what in VENOM_CONTRACT:
        real = tree.find(path)
        if not real or path.endswith(".cfg"):
            continue
        data = tree.read(real)
        print("", file=out)
        if path.endswith(".md3"):
            info = parse_md3(real, data)
            venom_rules(info, real)
            # Every texture an MD3 points at must be in the same tree (the
            # game also tries .jpg when .tga is missing, R_FindShader).
            for s in info.surfaces:
                for sh in s.shaders:
                    stem = os.path.splitext(sh.replace("\\", "/").lstrip("/"))[0]
                    tex = tree.find(stem + ".tga") or tree.find(stem + ".jpg")
                    if sh and not tex:
                        info.add(WARN, f"texture for shader {sh!r} not found in this tree"
                                 " (fine only if a .shader script defines it)")
                    elif tex and tex.lower() not in contract_paths and tex not in skins:
                        skins.append(tex)
            report(info, out=out)
        elif path.endswith(".tga"):
            info = tgacheck.parse_tga(real, data)
            tgacheck.venom_rules(info, real)
            tgacheck.report(info, out=out)
        elif path.endswith(".wav"):
            info = wavcheck.parse_wav(real, data)
            wavcheck.venom_rules(info, real)
            wavcheck.report(info, out=out)
        errors += info.count(ERROR)
        warnings += info.count(WARN)
    for tex in skins:
        print("", file=out)
        if not tex.lower().endswith(".tga"):
            print(f"== {tex} ==\n  INFO: JPG texture, not checked (fine for opaque skins)", file=out)
            continue
        info = tgacheck.parse_tga(tex, tree.read(tex))
        tgacheck.venom_rules(info, tex)
        tgacheck.report(info, out=out)
        errors += info.count(ERROR)
        warnings += info.count(WARN)
    print(f"\nchecklist: {'FAIL' if errors else 'OK'} ({errors} errors, {warnings} warnings)", file=out)
    return 1 if errors or (strict and warnings) else 0


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Inspect MD3 models and check them against ET: Legacy rules.")
    ap.add_argument("files", nargs="+",
                    help="model.md3, archive.pk3:path/inside.md3, or (with --venom) a mod folder or pk3")
    ap.add_argument("--require-tags", default="",
                    help="comma-separated tag names that must exist (exact case), e.g. tag_barrel,tag_flash")
    ap.add_argument("--venom", action="store_true",
                    help="apply the Venom rules (wishlist §3.3); a folder/pk3 runs the whole checklist")
    ap.add_argument("--all-frames", action="store_true", help="list every frame, not only frame 0")
    ap.add_argument("--strict", action="store_true", help="treat warnings as failures")
    args = ap.parse_args(argv)
    required = [t.strip() for t in args.require_tags.split(",") if t.strip()]

    rc = 0
    for spec in args.files:
        is_root = os.path.isdir(spec) or (spec.lower().endswith((".pk3", ".zip")) and os.path.isfile(spec))
        if args.venom and is_root:
            try:
                rc = max(rc, venom_checklist(spec, strict=args.strict))
            except (OSError, zipfile.BadZipFile) as exc:
                print(f"== {spec} ==\n  ERROR: cannot read: {exc}")
                rc = max(rc, 2)
            continue
        try:
            name, data = tgacheck.read_input(spec)
        except (OSError, zipfile.BadZipFile) as exc:
            print(f"== {spec} ==\n  ERROR: cannot read: {exc}")
            rc = max(rc, 2)
            continue
        md3 = parse_md3(name, data)
        if md3.version:
            check_required_tags(md3, required)
            if args.venom:
                venom_rules(md3, name)
        report(md3, args.all_frames)
        if md3.count(ERROR) or (args.strict and md3.count(WARN)):
            rc = max(rc, 1)
    return rc


if __name__ == "__main__":
    sys.exit(main())
