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
"""youtube_art - the YouTube thumbnails, channel banner and avatar.

Makes the thumbnails youtube/<name>/<name>-thumbnail.png (one folder
per video, see youtube/README.md) and youtube/channel/ of this
repository from three inputs we own or may use:

- the finished English gameplay videos in videos/ (one still per video,
  the times are in THUMBS below - every frame was checked by eye: no
  console, cursor, chat caret, DEVELOPMENT BUILD tag, caption of the
  video itself, non-bot names);
- the VanguardMod logo, vanguard/assets-source/branding/logo_master.png
  (2048x2048 RGBA, our own artwork);
- Liberation Sans Bold, vanguard/etmain/fonts/LiberationSans-Bold.ttf
  (SIL Open Font License 1.1, see vanguard/NOTICE). Not the DIN font of
  the video cards: its licence is not documented in our repositories,
  and a thumbnail is a stand-alone image that is shared on its own.

Why the layout is like this:
- YouTube thumbnails: 1280x720 (16:9, the size YouTube recommends), PNG
  under 2 MB (the upload limit). They are seen at ~360 px wide in lists,
  so one or two huge words, a thick black outline for contrast on any
  frame, and the logo small in a corner. The bottom-right corner stays
  free: YouTube puts the video length there.
- Banner: 2560x1440 (YouTube's recommended size). Only the centre
  1546x423 px is shown on every device (the "safe area"), so the logo,
  the name and the tagline sit inside it; the rest is a darkened strip
  of gameplay that TVs and wide desktops show around it.
- Avatar: 800x800, shown as a circle, so the logo is fitted into the
  inscribed circle with a margin; dark background like the website.

Usage (a throw-away venv with Pillow + imageio-ffmpeg, as for the other
tools here; nothing in the repositories depends on them):

    python3 youtube_art.py --vanguard <path to vanguard checkout> \\
        --media <path to this repository>

Writes the PNGs in place; run it again after a video or the logo changes
and check every image by eye before committing.
"""
import argparse
import os
import subprocess
import sys
import tempfile

# Brand colours of the video cards (trailer_music.py), so the thumbnails
# look like the end cards the viewer sees in the video.
RED = (183, 28, 28)
LIGHT = (232, 227, 219)
DARK = (16, 16, 18)

# name -> (source video in videos/, time of the still in s, big word(s),
# small line). The times: trailer 37.0 s flamethrower in the arch (no
# HUD); Hide 'n Seek 28.0 s a seeker's room on adlernest_hns (no HUD);
# Zombie 106.0 s a green zombie with a knife leaps at a Thompson;
# Gun Game 116.4 s "[BOT]Hitnrun WINS THE ROUND" and a fireball (bots
# only; a little later the round banner's "next round" line and a name
# tag overlap less, but the fireball is gone); One in the Chamber 70.5 s
# bots charge across the square, a pistol in the foreground (bright,
# sharp; no caption of the video there; 2.4 s into the second drop).
THUMBS = {
    # the key is the video's folder in youtube/ (= its file name in videos/)
    'trailer-music': ('trailer-music.mp4', 37.0, 'VANGUARDMOD', 'THE ET: LEGACY MOD'),
    'hns-gameplay': ('hns-gameplay.mp4', 28.0, "HIDE ’N SEEK", 'NEW GAME MODE'),
    'zombie-gameplay': ('zombie-gameplay.mp4', 106.0, 'ZOMBIE', 'NEW GAME MODE'),
    'gungame-gameplay': ('gungame-gameplay.mp4', 116.4, 'GUN GAME', 'NEW GAME MODE'),
    'oitc-gameplay': ('oitc-gameplay.mp4', 70.5, 'ONE IN THE CHAMBER', 'NEW GAME MODE'),
}

# The banner's background: one still without HUD (the music trailer's
# flamethrower in the arch, the same frame as the trailer thumbnail).
# 2560x1440 is 16:9 like the video, so the whole frame fits without a
# crop. A first try with three HUD stills side by side zoomed the HUD
# text up to huge, unreadable-but-distracting lines around the safe area.
BANNER_STILL = ('trailer-music.mp4', 37.0)


def ffmpeg_exe():
    """The static ffmpeg of imageio-ffmpeg (same as encode.py uses)."""
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def still(video, t, tmp):
    """One full-size frame of <video> at <t> s as a Pillow image."""
    from PIL import Image
    out = os.path.join(tmp, '%s-%.2f.png' % (os.path.basename(video), t))
    # -ss before -i: fast seek; exact enough for a still.
    subprocess.run([ffmpeg_exe(), '-loglevel', 'error', '-y', '-ss', '%.3f' % t,
                    '-i', video, '-frames:v', '1', out], check=True)
    return Image.open(out).convert('RGB')


def cover(img, w, h):
    """Scale and centre-crop <img> to exactly w x h (no letterbox)."""
    from PIL import Image
    s = max(w / img.width, h / img.height)
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x = (img.width - w) // 2
    y = (img.height - h) // 2
    return img.crop((x, y, x + w, y + h))


def logo_img(path, size):
    """The logo trimmed to its visible pixels, fitted into size x size."""
    from PIL import Image
    lg = Image.open(path).convert('RGBA')
    lg = lg.crop(lg.getbbox())       # the master has a wide transparent margin
    s = size / max(lg.width, lg.height)
    return lg.resize((round(lg.width * s), round(lg.height * s)), Image.LANCZOS)


def fit_font(draw, text, font_path, max_w, start):
    """The largest font size <= start at which <text> is <= max_w wide."""
    from PIL import ImageFont
    size = start
    while size > 20:
        f = ImageFont.truetype(font_path, size)
        if draw.textlength(text, font=f) <= max_w:
            return f
        size -= 4
    return ImageFont.truetype(font_path, size)


def grade(img):
    """A little more contrast and colour: ET's textures are flat on a
    small thumbnail."""
    from PIL import ImageEnhance
    img = ImageEnhance.Contrast(img).enhance(1.12)
    return ImageEnhance.Color(img).enhance(1.15)


def shade(img, left=0.0, bottom=0.0):
    """Darken towards the left and/or the bottom edge (gradients), so the
    white text reads on bright desert frames too."""
    from PIL import Image
    w, h = img.size
    mask = Image.new('L', (w, h), 0)
    px = mask.load()
    for y in range(h):
        fy = max(0.0, (y / h - (1 - bottom)) / bottom) if bottom else 0.0
        for x in range(0, w, 4):        # 4-px steps: plenty for a gradient
            fx = max(0.0, 1 - x / (w * left)) if left else 0.0
            # up to almost black at the bottom: the HUD's portrait / HP
            # lines and the kill feed sit right behind the big words and
            # made them look busy at 230
            a = int(250 * min(1.0, max(fx, fy) ** 0.8))
            for k in range(x, min(x + 4, w)):
                px[k, y] = a
    black = Image.new('RGB', (w, h), (0, 0, 0))
    return Image.composite(black, img, mask)


def thumbnail(name, media, logo, font, out):
    from PIL import ImageDraw, ImageFont
    video, t, big, small = THUMBS[name]
    with tempfile.TemporaryDirectory() as tmp:
        img = grade(cover(still(os.path.join(media, 'videos', video), t, tmp), 1280, 720))
    img = shade(img, left=0.62, bottom=0.45)
    d = ImageDraw.Draw(img)
    # the big word(s), bottom left, white with a thick black outline
    f1 = fit_font(d, big, font, 1280 - 2 * 56 - 160, 190)
    bb = d.textbbox((0, 0), big, font=f1, stroke_width=10)
    y = 720 - 64 - (bb[3] - bb[1])
    d.text((56 - bb[0], y - bb[1]), big, font=f1, fill=LIGHT,
           stroke_width=10, stroke_fill=(0, 0, 0))
    # the small line on a red bar above it (the red rule of the end cards)
    f2 = ImageFont.truetype(font, 46)
    sb = d.textbbox((0, 0), small, font=f2)
    bw, bh = sb[2] - sb[0] + 36, sb[3] - sb[1] + 22
    by = y - bh - 18
    d.rectangle([56, by, 56 + bw, by + bh], fill=RED)
    d.text((56 + 18 - sb[0], by + 11 - sb[1]), small, font=f2, fill=(255, 255, 255))
    # the logo top left (top right is the minimap in HUD frames)
    lg = logo_img(logo, 170)
    img.paste(lg, (40, 30), lg)
    img.save(out, optimize=True)


def banner(media, logo, font, out):
    from PIL import Image, ImageDraw, ImageFont
    W, H = 2560, 1440
    SW, SH = 1546, 423                     # YouTube's safe area
    sx, sy = (W - SW) // 2, (H - SH) // 2
    # background: the still, softly blurred and darkened, so TVs and
    # wide desktops show gameplay around the safe area but it never
    # competes with the text
    from PIL import ImageFilter
    with tempfile.TemporaryDirectory() as tmp:
        bg = cover(still(os.path.join(media, 'videos', BANNER_STILL[0]), BANNER_STILL[1], tmp), W, H)
    bg = bg.filter(ImageFilter.GaussianBlur(6))
    bg = Image.blend(bg, Image.new('RGB', (W, H), DARK), 0.55)
    # a darker band behind the safe area for the text
    band = Image.new('L', (W, H), 0)
    ImageDraw.Draw(band).rectangle([0, sy - 40, W, sy + SH + 40], fill=150)
    bg = Image.composite(Image.new('RGB', (W, H), (0, 0, 0)), bg, band)
    d = ImageDraw.Draw(bg)
    # red rules above and below the band (brand accent)
    d.rectangle([0, sy - 46, W, sy - 40], fill=RED)
    d.rectangle([0, sy + SH + 40, W, sy + SH + 46], fill=RED)
    # inside the safe area: logo left, name + tagline + address right
    lg = logo_img(logo, SH - 30)
    lx = sx + 10
    bg.paste(lg, (lx, sy + (SH - lg.height) // 2), lg)
    tx = lx + lg.width + 60
    maxw = sx + SW - tx - 10
    f1 = fit_font(d, 'VANGUARDMOD', font, maxw, 170)
    d.text((tx, sy + 40), 'VANGUARDMOD', font=f1, fill=LIGHT,
           stroke_width=4, stroke_fill=(0, 0, 0))
    f2 = fit_font(d, 'A mod for Wolfenstein: Enemy Territory (ET: Legacy)', font, maxw, 52)
    d.text((tx, sy + 235), 'A mod for Wolfenstein: Enemy Territory (ET: Legacy)',
           font=f2, fill=LIGHT)
    f3 = ImageFont.truetype(font, 46)
    d.text((tx, sy + 315), 'vanguardmod.com', font=f3, fill=(235, 80, 70))
    bg.save(out, optimize=True)


def avatar(logo, out):
    from PIL import Image, ImageDraw
    S = 800
    img = Image.new('RGB', (S, S), DARK)
    # a faint red glow in the middle so the logo's dark outlines stand
    # off the background
    glow = Image.new('L', (S, S), 0)
    ImageDraw.Draw(glow).ellipse([90, 90, S - 90, S - 90], fill=60)
    from PIL import ImageFilter
    glow = glow.filter(ImageFilter.GaussianBlur(90))
    img = Image.composite(Image.new('RGB', (S, S), RED), img, glow)
    # the logo inside the inscribed circle (YouTube crops the avatar
    # round): the wing tips are near the corners of the logo's bounding
    # box, so it must fit the circle diagonally - 540 px keeps them
    # ~25 px inside (640 px cut the tips off, checked with a circle mask)
    lg = logo_img(logo, 540)
    img.paste(lg, ((S - lg.width) // 2, (S - lg.height) // 2 + 6), lg)
    img.save(out, optimize=True)


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--vanguard', required=True, help='vanguard checkout (logo, font)')
    ap.add_argument('--media', required=True, help='this repository')
    a = ap.parse_args(argv)
    logo = os.path.join(a.vanguard, 'assets-source', 'branding', 'logo_master.png')
    font = os.path.join(a.vanguard, 'etmain', 'fonts', 'LiberationSans-Bold.ttf')
    yt = os.path.join(a.media, 'youtube')
    os.makedirs(os.path.join(yt, 'channel'), exist_ok=True)
    for name in THUMBS:
        # one folder per video (owner request 2026-12-15): the thumbnail
        # sits next to the video and its upload text
        os.makedirs(os.path.join(yt, name), exist_ok=True)
        thumbnail(name, a.media, logo, font, os.path.join(yt, name, name + '-thumbnail.png'))
    banner(a.media, logo, font, os.path.join(yt, 'channel', 'banner.png'))
    avatar(logo, os.path.join(yt, 'channel', 'avatar.png'))


if __name__ == '__main__':
    main(sys.argv[1:])
