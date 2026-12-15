# Trickjump gameplay

<!-- Metadata for the YouTube upload of videos/trickjump-gameplay.mp4 (EN).
     Plain text only (YouTube rejects < and >). Chapters from the beat
     grid of the cut (cut list CUT_TJ of trailer_music.py; that list and
     the beat file are not in tools/video/ yet; beats of
     the song "Weightless": bar n starts at n x 2.196 s):
     bar 7 speed and splits (0:15), bar 13 finish and record (0:28),
     bar 18 practice (0:39), bar 24 the rules (0:52), bar 28.5 building
     a course (1:02), bar 34 the record run (1:14), end card bar 43
     (1:34); first at 0:00, at least three, each at least 10 s apart.
     Trickjump is a stable mode (since mod v0.21.0); the footage is from
     the public v0.24.1 release. -->

Everything for this upload is in this folder: the video [`trickjump-gameplay.mp4`](trickjump-gameplay.mp4) (English, 1080p) and the thumbnail [`trickjump-gameplay-thumbnail.png`](trickjump-gameplay-thumbnail.png). Copy each grey block below into YouTube Studio as it is.

## Title (78 characters)

```
Trickjump in Wolfenstein: Enemy Territory | VanguardMod game mode (ET: Legacy)
```

## Description (chapters included)

```
Trickjump is a game mode of VanguardMod, a mod for Wolfenstein: Enemy Territory built on ET: Legacy. A timed course on a stock map: leave the start zone and the clock runs, pass the checkpoints in order, cross the finish - and chase your personal best and the server record. Nobody can hurt anybody; it is just you, the map and the clock.

Chapters
0:00 Intro and the course
0:15 Speed meter and splits
0:28 New personal best, new server record
0:39 Practice: /save, /load and /tjreset
0:52 Nobody gets hurt, endless sprint
1:02 Build your own course
1:14 The record run

How it works
- A course: a start zone, numbered checkpoints and a finish, drawn in the map as glowing outlines
- The clock starts the moment you leave the start zone and stops at the finish
- A speed meter shows your horizontal speed in units per second
- Splits: every checkpoint against your personal best and the server record, green or red
- Best times are kept per course; a new server record is announced to everybody
- Practice: /save and /load a spot (a loaded run never counts), /tjreset puts you back into the start zone
- Nobody gets hurt: no damage from other players, knife only by default, the sprint bar never runs out
- Admins place the zones in game with /vg_tj_zone; checkpoints count in their order and a missing one is named
- Server admins: vg_mode trickjump or /callvote mode trickjump

Get VanguardMod (free)
Website: https://vanguardmod.com
Download: https://github.com/vanguardmod/vanguard-mod/releases
Manual (English and German, PDF and HTML): https://github.com/vanguardmod/vanguard-manual/releases
Discord: https://vanguardmod.com/discord
GitHub: https://github.com/vanguardmod

Recorded in game with VanguardMod v0.24.1 on oasis, on a course placed in the Axis garrison streets.

Music: wahke – Weightless

VanguardMod is a community project, not affiliated with the owners of Wolfenstein: Enemy Territory.

#Wolfenstein #EnemyTerritory #ETLegacy
```

## Tags

```
VanguardMod, Trickjump, trick jump, trickjumping, speedrun, timer, checkpoints, server record, movement, Wolfenstein Enemy Territory, Enemy Territory, ET Legacy, ETLegacy, Wolfenstein, W:ET, ET mod, game mode, retro FPS, WW2 shooter, free FPS
```

## Settings

| Field | Value |
|---|---|
| File | [`trickjump-gameplay.mp4`](trickjump-gameplay.mp4) (1920x1080, 1:40.0, music only; the same file as `videos/trickjump-gameplay.mp4`) |
| Thumbnail | [`trickjump-gameplay-thumbnail.png`](trickjump-gameplay-thumbnail.png) (1280x720) |
| Playlist | Game modes |
| Category | Gaming |
| Audience | No, it's not made for kids |
| Language (video + title/description) | English |
| Licence | Standard YouTube Licence |
| Upload order | 6 of 12 (after One in the Chamber) |

## End screen and cards

- End screen (last 5-20 s, over the end card from 1:34): "Subscribe"
  and "Playlist: Game modes" (or the trailer).
- Card at 0:39 (practice): link to the One in the Chamber video.

## Chapters

Already in the description above (YouTube makes the chapters from its timestamps); here only to check them after the upload:

```
0:00 Intro and the course
0:15 Speed meter and splits
0:28 New personal best, new server record
0:39 Practice: /save, /load and /tjreset
0:52 Nobody gets hurt, endless sprint
1:02 Build your own course
1:14 The record run
```

## Thumbnail (how it was made)

`trickjump-gameplay-thumbnail.png`, 1280x720, made with
`tools/video/youtube_art.py` (the same look as the other thumbnails):
still from the English RENDER of the record run in third person
(tj-runB3p-en.mkv at 9.82 s), the split line "CP 3/3 -1.380 PB" above
the big word (only the mode's own HUD). Since the re-cut to the new
song this exact frame is no longer in the video (the 3rd-person finish
repeat was cut), so the PNG stays as made from the render (the same
way as the Last Man Standing thumbnail). Big word "TRICKJUMP", red bar
"NEW GAME MODE". For `THUMBS` in youtube_art.py the still needs that
render (or a caption-free export of the shot).
