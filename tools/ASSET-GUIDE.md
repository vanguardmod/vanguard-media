# Asset guide: models, textures and sounds for VanguardMod

**Deutsch:** [ASSET-GUIDE.de.md](ASSET-GUIDE.de.md)

This guide is for everyone who makes 3D models, textures or sounds for
[VanguardMod](https://github.com/vanguardmod/vanguard-mod) (ET: Legacy 2.83.2).
The first job is the **Venom** rotary gun (asset wishlist §3.3, see the
[Venom checklist](#5-venom-checklist) below), but everything here applies to
any weapon model.

What this folder contains:

- this guide (links to the tools, the rules the game imposes, the Venom checklist);
- our own small check scripts [`md3check.py`](md3check.py),
  [`tgacheck.py`](tgacheck.py) and [`wavcheck.py`](wavcheck.py) (MIT licence,
  Python 3.9+ standard library, nothing to install).

What it does **not** contain: any third-party program, add-on, model,
texture or sound. We only link to the official project pages. Download tools
from there, never from mirrors or re-uploads.

Contents:

1. [Origin and licence of assets](#1-origin-and-licence-of-assets)
2. [Tools](#2-tools)
3. [What the game expects](#3-what-the-game-expects)
4. [Our check scripts](#4-our-check-scripts)
5. [Venom checklist](#5-venom-checklist)

---

## 1. Origin and licence of assets

Everything that goes into VanguardMod must be **your own work**, or carry a
licence that allows us to ship it in the mod pk3 (for example CC0 or CC-BY,
with the attribution noted in the delivery). The rules:

- **No ripped assets.** Nothing taken, traced, converted or "remixed" from
  other games or mods: **no Return to Castle Wolfenstein** (its source code
  is GPL, its models, textures and sounds are **not**), **no NoQuarter, no
  Jaymod, no ETPro**, no stock W:ET files, no commercial packs.
- **The Venom needs its own design.** Do not rebuild the RTCW Venom; a
  WW2-era "prototype" Gatling is the idea in the wishlist.
- **Stock files as a size reference only.** You may open a stock ET model
  from your own game install to compare size and orientation (see
  [Scale](#33-scale-and-units)). Do not model on top of it, do not copy its
  UVs or texture, and delete it from your scene before you export.
- **Photos and textures:** only photos you took yourself, or textures under
  a licence like CC0 that allows redistribution in a game. Write the source
  and licence of every external part into the delivery note.
- **Sounds:** record or synthesise them yourself, or use samples under a
  licence that allows redistribution (CC0, CC-BY with attribution). No
  sounds cut from films, games or sample libraries whose licence forbids
  redistribution as raw files (a pk3 is a zip anyone can open).
- **Tool licences do not affect your work.** Blender, GIMP, Krita and
  Audacity are GPL programs, but what you create with them is yours.
- **Credits:** assets by the project owner are credited to **wahke**. Other
  contributors choose the name they want to be credited with.

The finished files go into the mod repository
([vanguardmod/vanguard-mod](https://github.com/vanguardmod/vanguard-mod), folder
`etmain/`, GPL-3.0-or-later code; asset sources under `assets-source/`).
State the licence of your delivery when you hand it in.

---

## 2. Tools

Overview first, details below. "Status" is as of December 2026.

| Tool | What for | Licence | Platforms | Status |
|---|---|---|---|---|
| [Blender](https://www.blender.org/download/) | Modelling, UVs, baking | GPL-2.0-or-later ([licence page](https://www.blender.org/about/license/)) | Windows, macOS, Linux | maintained |
| [RtCW:ET Blender Model Tools](https://github.com/mino-git/rtcw-wet-blender-model-tools) | Blender add-on: import/export MD3, MDC, MDS, MDM/MDX, TAG | GPL-2.0 | wherever its Blender version runs | **old**: built for Blender 2.80 (and 2.79), last update Aug 2024, no Blender 4.x support |
| [Maverick Model 3D](https://clover.moe/mm3d) | Small modeller with native MD3 import/export incl. tags | GPL-2.0-or-later | Windows, macOS, Linux ([Flathub](https://flathub.org/apps/moe.clover.mm3d)) | maintained (1.3.15, Aug 2024) |
| [Q3 Model Tool](https://github.com/isRyven/Q3-Model-Tool) ("ET Model Tool") | Fix-ups: add/rotate tags, rename shaders, move origin, scale | MIT | Windows | **old, unmaintained** (v1.6.2, release 2019) |
| [MD3View](https://github.com/UberGames/MD3View) | Quick MD3 viewer | GPL-3.0-or-later | Windows (source only) | **old, unmaintained** (2011), no official binary any more |
| [Castle Model Viewer](https://castle-engine.io/castle-model-viewer) | MD3 viewer with animation playback | GPL-2.0-or-later | Windows, macOS, Linux | maintained (5.2.0 stable) |
| Browser MD3 viewer | – | – | – | **none found** that we can recommend, see below |
| [Audacity](https://www.audacityteam.org/download/) | Cutting, looping, exporting WAV | GPL-3.0 ([licence](https://github.com/audacity/audacity/blob/master/LICENSE.txt)) | Windows, macOS, Linux | maintained (4.0.2) |
| [GIMP](https://www.gimp.org/downloads/) | Textures, icons, TGA export | GPL-3.0-or-later ([licence](https://www.gimp.org/about/COPYING)) | Windows, macOS, Linux | maintained (3.2.8) |
| [Krita](https://krita.org/en/download/) | Painting textures | GPL-3.0 ([licence](https://krita.org/en/about/license/)) | Windows, macOS, Linux | maintained |
| [NetRadiant-custom](https://garux.github.io/NRC/) | Map editor | GPL-2.0 / LGPL-2.1 / BSD (mixed, see repo) | Windows, Linux | maintained; **not needed for weapons** |

### Blender and the RtCW:ET model tools add-on

Blender is the main tool. Blender itself cannot write MD3; the
[RtCW:ET Blender Model Tools](https://github.com/mino-git/rtcw-wet-blender-model-tools)
add-on adds import and export for MD3, MDC, MDS, MDM/MDX and TAG.

**Blender versions (checked December 2026):** the add-on's
[download page](https://mino-git.github.io/rtcw-wet-blender-model-tools/downloads.html)
offers a build for **Blender 2.80** (v1.0.0 rc5, last updated August 2024)
and an import/export-only build for Blender 2.79. Its code declares Blender
2.80 as the minimum. There is no build for Blender 3.x, 4.x or 5.x, and two
issues asking for Blender 4.3 support are open without an answer
([#21](https://github.com/mino-git/rtcw-wet-blender-model-tools/issues/21),
[#22](https://github.com/mino-git/rtcw-wet-blender-model-tools/issues/22)).
We have **not** tested the add-on in newer Blender versions ourselves.

A workflow that does not depend on that:

1. Model, UV and texture in the current Blender.
2. Install the official **Blender 2.80** build as a second, portable copy
   (zip/tar from [download.blender.org](https://download.blender.org/release/Blender2.80/);
   it does not touch your main install) and install the add-on there
   (Edit → Preferences → Add-ons → Install, search "rtcw", enable).
3. Move the mesh over as **OBJ** (keeps UVs and material names). Newer
   `.blend` files do not open reliably in old Blender.
4. In Blender 2.80: add the tags, check the material names, export MD3.

Add-on rules (from its [user guide](https://mino-git.github.io/rtcw-wet-blender-model-tools/user_guide.html)):

- Tools are in the 3D view sidebar (N), **Object Mode only**.
- A **tag** is an **Empty** with display type **Arrows**, named `tag_…`
  (lower case). The Empty's X arrow is the tag's forward direction.
- The **material name is the shader name** that ends up in the MD3, e.g.
  `models/weapons2/venom/venom.tga`. Node setups are ignored.
- **Triangulate** meshes and **apply modifiers and scale** before export;
  modifiers are not exported. Only the active UV map is used.
- Make the top-level collection active; everything visible in it is
  exported. For a static weapon set the frame range to one frame.
- Coordinates are written 1:1: one Blender unit = one game unit. Set the
  scene's unit system to *None* to avoid "metres" confusion.

### Maverick Model 3D

A small, maintained modeller that reads and writes MD3 directly, tags
included (tags are called **Points** in Maverick; its manual has a
[Quake MD3 page](https://clover.moe/mm3d_manual/olh_quakemd3.html)). Good for
checking an export, fixing tags or doing simple models without the Blender
version dance. Downloads for Windows, macOS and Flathub on
[clover.moe/mm3d](https://clover.moe/mm3d); source on
[GitHub](https://github.com/clover-moe/mm3d). Version 1.3.13 and later need
OpenGL 3; if it crashes on start on an old Windows PC, the site recommends 1.3.12.

### Q3 Model Tool ("ET Model Tool")

A Windows tool from the RTCW/ET modding days, published with source under
MIT ([repo](https://github.com/isRyven/Q3-Model-Tool),
[releases](https://github.com/isRyven/Q3-Model-Tool/releases),
[documentation](https://isryven.github.io/Q3-Model-Tool/)). Useful for
fix-ups on a finished MD3: add a tag by hand, invert/swap tag axes, rename
shaders and surfaces, move the origin, scale. **Old and unmaintained**
(v1.6.2, 2019 release of the code); keep a copy of your file before editing.

### MD3View

The classic quick viewer (Raven Software's build). The original download
host is gone; what is left is a source mirror of the last official build
([UberGames/MD3View](https://github.com/UberGames/MD3View), GPL-3.0-or-later,
Visual Studio project, Windows). **Old (2011), unmaintained, no official
binary.** Only use it if you build it yourself; Maverick and Castle Model
Viewer cover the same need.

### MD3 animation viewer: Castle Model Viewer

[Castle Model Viewer](https://castle-engine.io/castle-model-viewer)
(GPL-2.0-or-later, [source](https://github.com/castle-engine/castle-model-viewer))
opens MD3 and plays its animation frames
([MD3 notes](https://castle-engine.io/md3)). It reads a Quake 3 style
`animation.cfg`, not ET's `weapon.cfg`; without one it plays all frames as
one animation, which is enough to check hand animations. For the Venom you
only need it if you make your own hands (reserved, see the checklist): the
gun itself is static.

### Browser MD3 viewer

We found **no maintained browser viewer** that opens your own MD3 file. The
web build of Castle Model Viewer is an
[early prerelease](https://castle-engine.io/web-demos/castle-model-viewer-mobile/)
and, as of its last announcement, could not open arbitrary files. Do not
upload unreleased assets to online converters: the file then sits on
someone else's server. Use a desktop viewer and `md3check.py`.

### Audacity (sounds)

[Audacity](https://www.audacityteam.org/download/) for cutting, fades,
looping and export. Export as **WAV, signed 16-bit PCM, mono**, project rate
**22050 Hz** (see [Sounds](#38-sounds-wav)). Do not export 32-bit float.

### GIMP or Krita (textures and icons)

Either works. [GIMP](https://www.gimp.org/downloads/) exports TGA directly:
in the export dialog switch **RLE compression off**; origin "bottom left"
is the classic choice (top left also loads in ET: Legacy). Flatten or keep
an alpha channel depending on the file (see [Textures](#36-textures-tga)).
[Krita](https://krita.org/en/download/) is the better painting program; check
its TGA output with `tgacheck.py`, or finish the export in GIMP.

### NetRadiant-custom

[NetRadiant-custom](https://garux.github.io/NRC/)
([repo](https://github.com/Garux/netradiant-custom)) is a map editor. It is
**not needed for weapon models**. It is only relevant if a model is placed
in a map as `misc_model`, which the Venom never is.

---

## 3. What the game expects

The rules below come from the ET: Legacy source (model loader
`src/renderer/tr_model.c`, image loaders `src/renderercommon/tr_image_tga.c`
and `src/renderer/tr_image.c`, sound loader `src/client/snd_codec_wav.c`) and
from the VanguardMod code for the Venom (`src/game/bg_vg_venom.c`,
`src/cgame/cg_vg_venom.c`, `etmain/weapons/venom.weap`).

### 3.1 File paths inside the pk3

A pk3 is a zip file. Paths inside it are relative to its root and always use
**forward slashes and lower case**. In the mod repository they live under
`etmain/` and are packed into `vanguard_v*.pk3` at build time.

| What | Path in the pk3 |
|---|---|
| Weapon models and their textures | `models/weapons2/venom/…` |
| Weapon sounds | `sound/weapons/venom/…` |
| HUD icons | `icons/…` |
| Limbo menu cards | `gfx/limbo/…` |
| Shader scripts (written by us) | `scripts/*.shader` |
| Weapon definition (written by us) | `weapons/venom.weap` |

The game matches paths inside a pk3 without regard to case, but folders on a
Linux server or client do not. Lower case everywhere avoids surprises.

**Quick test of your own files:** put them, with the paths above, into a zip,
rename it e.g. `zz_venom_test.pk3`, copy it into the `vanguard/` folder of
your ET: Legacy install, start the game with the mod and a local map
(`/devmap oasis`). Pure servers only load pk3s the server has, so test
locally. Run the [checklist](#5-venom-checklist) on that pk3 first.

### 3.2 MD3 basics

- MD3 **version 15**, triangles only. ET also uses MDC (compressed MD3);
  deliver MD3, the game tries `.md3` first.
- A static weapon has **one frame**.
- Each **surface** has one shader. Keep each surface under **1000
  vertices**: ET: Legacy accepts up to 10000 and drops the model above that,
  but the original 2.60b renderer and many tools stop at about 1000. Split
  big meshes into several surfaces.
- Surface names: lower case. The game cuts a trailing `_x` from a surface
  name (`barrel_1` becomes `barrel`); this only matters for `.skin` files.
- Vertex positions are stored in 1/64-unit steps, at most ±512 units from
  the origin. An exporter clamps anything further out without warning.
- Frame bounds are used for culling. Re-export instead of editing vertices
  in a hex editor, or the model vanishes at the screen edges.

### 3.3 Scale and units

- **1 game unit ≈ 1 inch ≈ 2.54 cm.** A standing player is 72 units tall
  (the bounding box goes from −24 to +48).
- First-person (`v_`) models are scaled for the view, not to real-world
  size. Size and place `v_venom.md3` like the stock
  `models/multiplayer/mg42/v_mg42.md3`: the Venom uses the stock MG42 hands
  and their animations, and the gun's origin goes onto the hands'
  `tag_weapon`. For reference (measured with `md3check.py` from a local
  pak0, not shipped here): `v_mg42.md3` is about **108 × 14 × 15 units**
  (X × Y × Z), origin at the grip area, muzzle (`tag_flash`) at about
  X = 70.
- The world model `venom.md3` sits in the player model's hand; the stock
  `models/multiplayer/mg42/mg42_3rd.md3` is about **50 × 34 × 17 units**.
- Axes: **+X forward** (along the barrel), **+Y left**, **+Z up**.

### 3.4 Tags

A tag is a named point with its own axes. The engine finds tags by exact,
**case-sensitive** name (`tag_barrel`, never `Tag_Barrel`).

| Tag | In which model | Used for |
|---|---|---|
| `tag_weapon` | the **hand** model (stock `v_mg42_hand.md3`) and the player model | where the gun's origin is attached. You do not need it in `v_venom.md3` (the stock `v_mg42.md3` has one at its origin; harmless). Required only in own hands `v_venom_hand.md3` (reserved). |
| `tag_barrel` | `v_venom.md3` **and** `venom.md3` – **required** | rotation axis of the barrel cluster, +X pointing forward along the barrels. The optional barrel models are attached here and rolled around +X. |
| `tag_flash` | `v_venom.md3` and `venom.md3` – strongly recommended | the muzzle. The stock MG42 muzzle flash and the start of the bullet tracers are placed here; without it both appear at the model's origin. |
| `tag_brass` | first person: the **hand** model (stock MG42 hands); third person: not used | where empty cases fly out in first person. Because the Venom uses the stock hands, the brass comes from the MG42's ejection point: put the Venom's ejection port near it (in `v_mg42.md3` the tag sits at about X −21, Y −7, Z −3). A `tag_brass` in `v_venom.md3` is optional; it marks the port for us. In third person the brass position is a fixed offset in `venom.weap`. |

Barrel models (`v_venom_barrel.md3`, `venom_barrel.md3`) need no tags: their
**origin must lie exactly on the rotation axis** and the barrels must run
along +X, or they wobble while spinning.

### 3.5 Polygon and texture budgets

| File | Triangles | Texture |
|---|---|---|
| `v_venom.md3` (first person) | about 1500–3000 (incl. barrels) | 512×512 |
| `venom.md3` (world) | about 500–1000 (incl. barrels) | 256×256 is enough |
| `iconw_venom.tga`, `iconw_venom_1_select.tga` | – | 128×64 with alpha |
| `gfx/limbo/venom_card.tga` (reserved) | – | 256×128 |

For comparison: the stock first-person MG42 has about 570 triangles. Keep
one texture per model if you can (a separate `venom_barrel.tga` for the
barrels is fine).

### 3.6 Textures (TGA)

- **24-bit** (no transparency) or **32-bit with alpha** (transparency,
  icons). No 16-bit, no palette/indexed images: the game refuses them.
- **Uncompressed.** ET: Legacy also loads RLE-compressed TGA, but some tools
  and older engines do not; uncompressed is always safe.
- **Power-of-two sizes** (64, 128, 256, 512 …), width and height
  independently. Other sizes are stretched up to the next power of two when
  loaded: blurry and wasteful.
- JPG is fine for opaque skins; icons need TGA because of the alpha channel.
- Check every file with `tgacheck.py` (or `md3check.py --venom` for the whole
  set).

### 3.7 Shaders

The name stored in an MD3 surface (the Blender material name) is a
**shader name**, usually just the texture path:
`models/weapons2/venom/venom.tga`. When no shader script defines that name,
the game loads the image itself (it tries `.tga`, then `.jpg`). That is all
a normal weapon needs.

A shader **script** (`scripts/*.shader`) is only needed for effects:
transparent cut-outs, shine, glow. Tell us what you want; we write the
script on the code side. Example of an alpha-tested part (cut-out edges,
both faces drawn):

```
models/weapons2/venom/venom_grill
{
	cull none
	{
		map models/weapons2/venom/venom_grill.tga
		alphaFunc GE128
		rgbGen lightingDiffuse
	}
}
```

Never use a disk path such as `C:\Users\…\venom.tga` as a material name.
`md3check.py` reports it as an error.

### 3.8 Sounds (WAV)

- **WAV, signed 16-bit PCM, mono, 22050 Hz.** 44100 Hz also loads; 11025 Hz
  sounds dull. Mono matters: weapon sounds are placed in 3D.
- **No 32-bit float, ADPCM or other compressed WAV.** ET: Legacy does not
  look at the WAV format tag; such a file plays as loud noise.
- **Loops (`venom_fire.wav`, `venom_fire_far.wav`):** the game loops the
  **whole file**. Loop points or markers stored in the WAV (`smpl`/`cue`
  chunks) are **ignored**. Cut the file so that its end flows into its start:
  cut at zero crossings, or crossfade the tail into the head, and listen
  with loop playback in Audacity. `wavcheck.py --loop` warns about an
  audible jump at the seam.
- No clipping; compare the loudness with the stock MG42 in game.

---

## 4. Our check scripts

Python 3.9 or newer, standard library only. Files can be on disk or inside a
pk3 (`archive.pk3:path/in/pk3`), so you never need an extracted copy of game
data. Exit code 0 = OK, 1 = a check failed, 2 = file not readable.

```
python md3check.py model.md3                       # what is inside, plus generic checks
python md3check.py --require-tags tag_barrel,tag_flash v_venom.md3
python md3check.py --venom models/weapons2/venom/v_venom.md3
python md3check.py --venom zz_venom_test.pk3       # the whole Venom checklist
python tgacheck.py --need-alpha --size 128x64 icons/iconw_venom.tga
python wavcheck.py --loop sound/weapons/venom/venom_fire.wav
```

`md3check.py` prints frames, tags (position and axes), surfaces with vertex
and triangle counts and shader names, totals and the bounding box with the
size in units and centimetres. Example (our own magazine model):

```
== models/vanguard/clip/clip_axis.md3 ==
MD3 v15, internal name 'models/vanguard/clip/clip_axis.md3', 9076 bytes
frames:    1
  frame 0 'clip': min (-1.59, -7.75, 0.00) max (1.59, 7.75, 2.09) radius 8.15
tags:      0
surfaces:  1
  clip               384 verts   216 tris
    shader models/vanguard/clip/clip_axis.tga
total:     216 triangles, 384 vertices
bounds:    min (-1.59, -7.75, 0.00) max (1.59, 7.75, 2.09) (frame 0 mesh)
size:      3.2 x 15.5 x 2.1 units (X x Y x Z, about 8 x 39 x 5 cm)
result:    OK (0 errors, 0 warnings)
```

`--venom` adds the Venom rules: `tag_barrel` present and pointing forward,
`tag_flash` present, triangle budget, textures under
`models/weapons2/venom/`, barrel models centred on the X axis. Given a
folder or pk3, it walks the whole checklist below and also runs the TGA and
WAV checks. `--strict` makes warnings fail too.

The tests (`tools/tests/`) build tiny synthetic files and need no game data.
Run them with `python -m unittest discover -s tools/tests`.

---

## 5. Venom checklist

This matches asset wishlist §3.3 and the asset list in
`src/game/bg_vg_venom.c`. **Required:** if one is missing, the weapon stays
off ("Venom assets not installed"). **Optional:** used when present.
**Reserved:** named now, not loaded today.

**Do not use or rebuild the RTCW Venom** – own design (see [§1](#1-origin-and-licence-of-assets)).

**Models** (MD3, textures TGA/JPG, power of two):

| File | What | Status | Notes |
|---|---|---|---|
| `models/weapons2/venom/v_venom.md3` | first-person model | **Required** | about 1500–3000 triangles; sits on `tag_weapon` of the stock MG42 hands (`models/multiplayer/mg42/v_mg42_hand.md3`), so align it like `v_mg42.md3`; needs **`tag_barrel`** on the barrel axis, pointing forward (+X) |
| `models/weapons2/venom/venom.md3` | world model (in other players' hands) | **Required** | about 500–1000 triangles, also with **`tag_barrel`** |
| `models/weapons2/venom/v_venom_barrel.md3` | rotating barrels, first person | Optional | origin exactly on the rotation axis; the code rolls it around +X of `tag_barrel`. Without it the barrels are part of the gun model and do not spin |
| `models/weapons2/venom/venom_barrel.md3` | rotating barrels, world | Optional | as above |
| `models/weapons2/venom/venom_pickup.md3` | model on the ground | Reserved | the Venom never lies on the ground (no map item, never dropped) |
| `models/weapons2/venom/venom.tga` (+ optional `venom_barrel.tga`) | textures | via the models | 512×512 first person, 256×256 is enough for the world; the MD3s must point to these paths |
| `models/weapons2/venom/v_venom_hand.md3` + `models/weapons2/venom/weapon.cfg` | own hands + animation table | Reserved | only if you want own hand animations; then two lines in `weapons/venom.weap` change |

First-person animations: the code uses the **MG42 hands and animations**
(raise, lower, fire, reload, idle), so a static gun model is enough.
Third-person player models use the mobile MG42 animations.

**Sounds** (`sound/weapons/venom/`, WAV mono 22050 Hz):

| File | What | Status | Length |
|---|---|---|---|
| `venom_spinup.wav` | barrels spin up | **Required** | ~0.5–0.8 s (default spin-up 0.6 s) |
| `venom_fire.wav` | continuous fire, **loop** | **Required** | ~0.5–1 s, seamless |
| `venom_spindown.wav` | barrels spin down | **Required** | ~0.8–1.2 s (default spin-down 1.0 s) |
| `venom_reload.wav` | reload | **Required** | ~3–3.5 s (reload time 3.5 s) |
| `venom_fire_far.wav` | fire from a distance, loop | Optional | like `venom_fire.wav` |
| `venom_empty.wav` | click on an empty belt | Optional (stock click otherwise) | < 0.3 s |
| `venom_pickup.wav` | pickup | Reserved (cannot be picked up) | < 0.5 s |

**Icons / HUD** (TGA with alpha):

| File | What | Status | Size |
|---|---|---|---|
| `icons/iconw_venom.tga` | weapon icon (HUD, kill feed) | **Required** | 128×64 |
| `icons/iconw_venom_1_select.tga` | weapon selection | **Required** | 128×64 |
| `gfx/limbo/venom_card.tga` | limbo weapon menu picture | Reserved (never in the limbo menu) | 256×128 |

Not needed from you: muzzle flash, brass, overheat hiss and bullet impacts
come from stock ET files; `weapons/venom.weap` is written by us and already
in the code.

**Before delivery:**

- [ ] All files from the tables, exact paths, lower case.
- [ ] `python md3check.py --venom your.pk3` ends with `checklist: OK`
      (warnings explained in the delivery note if any remain).
- [ ] `tag_barrel` (and ideally `tag_flash`) in both gun models.
- [ ] `venom_fire.wav` loops without a click (listen with loop playback).
- [ ] Origin and licence of every part written down; nothing from other
      games or mods.
