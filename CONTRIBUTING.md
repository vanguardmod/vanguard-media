# Contributing to VanguardMod media

**Deutsch:** [CONTRIBUTING.de.md](CONTRIBUTING.de.md)

The general rules (workflow, Conventional Commits, changelog, English +
German, bug reports, security) are in the
[organisation guide](https://github.com/vanguardmod/.github/blob/main/CONTRIBUTING.md).
This file adds what is special about this repository.

## Before you submit images

The media here are **not openly licensed** (see [Copyright](README.md#copyright)).
Community screenshots and GIFs are welcome. The rules:

1. **Open an issue first** (or attach the image to an issue) and say what
   it shows; VanguardMod picks what fits the manual, website or social media.
2. **Only your own work:** you took the screenshot / recorded the GIF
   yourself, from VanguardMod. No images of other people's work.
3. **Privacy:** no real player names other than yours (with your consent),
   no IP addresses, no GUIDs, no chat with personal data — blur or crop.
4. **Usage rights:** by submitting you allow VanguardMod to use, crop,
   edit and publish the image without time limit and free of charge (manual,
   website, release notes, social media). Like all media here it then
   falls under the VanguardMod copyright notice in the README.
5. **Credit:** you are named in the folder's `INDEX.md` (your nickname,
   or anonymous if you prefer). Changed your mind? Open an issue — the
   image is taken out of future versions.

## Adding or replacing a screenshot

1. Put it into the matching folder (`hitboxes/`, `fun-modes/`, `menus/`,
   `console/`, `config-builder/`, `website/`). Animated GIFs go into
   `gifs/` as `<topic>-<detail>[-de].gif` (3–8 s, max 800 px wide,
   < 1.5 MB) with a line in `gifs/INDEX.md`. Video clips go into
   `videos/` as `<topic>-<detail>[-de].mp4` (15–40 s, trailer up to 120 s, H.264, ideally
   < 8 MB) with a poster `<name>.png` and a line in `videos/INDEX.md`;
   how they are made: [`tools/video/README.md`](tools/video/README.md).
2. Name it `<topic>-<detail>[-de].png`, lowercase, hyphens; `-de` marks
   a German-UI variant. Text in the image? Provide the English **and**
   the German variant where the UI has both.
3. PNG, 1280x720 for in-game shots unless a crop is clearer.
4. Add a line to the folder's `INDEX.md`: file, what it shows, mod
   version, map, relevant cvars, date, so the shot can be reproduced.
5. **No player names** other than test bots / `VGTester`, **no IP
   addresses, no GUIDs**, no passwords or rcon passwords in the image
   (check the console and the scoreboard).
6. Add a line under `[Unreleased]` in [CHANGELOG.md](CHANGELOG.md).
7. If the manual uses the image, the [docs](https://github.com/vanguardmod/vanguard-manual)
   repository needs a matching change: it copies images into its own
   `images/` folder.

There is no build or CI here; a maintainer checks the images by eye.
