# Last Man Standing gameplay

<!-- Metadata for the YouTube upload of videos/lms-gameplay.mp4 (EN).
     Plain text only (YouTube rejects < and >). Chapters from the beat
     grid of the cut (cut list CUT_LMS of trailer_music.py; that list and
     the beat file are not in tools/video/ yet; beats of
     the song "Last Heartbeat": bar n starts at 1.436 + n x 1.821 s):
     bar 9 free-for-all (0:17), bar 31 hurry-up (0:57), bar 44 the last
     man standing (1:21), bar 53 team variant (1:37), bar 64 more lives
     (1:57), end card bar 72 (2:12); first at 0:00, at least three, each
     at least 10 s apart.
     Last Man Standing is a stable mode (since mod v0.21.0); the footage
     is from the public v0.24.1 release, bots only. -->

Everything for this upload is in this folder: the video [`lms-gameplay.mp4`](lms-gameplay.mp4) (English, 1080p) and the thumbnail [`lms-gameplay-thumbnail.png`](lms-gameplay-thumbnail.png). Copy each grey block below into YouTube Studio as it is.

## Title (86 characters)

```
Last Man Standing in Wolfenstein: Enemy Territory | VanguardMod game mode (ET: Legacy)
```

## Description (chapters included)

```
Last Man Standing is a game mode of VanguardMod, a mod for Wolfenstein: Enemy Territory built on ET: Legacy. One life per round, nobody respawns: every player fights for himself, and the last one on his feet wins the round. Wait too long and the hurry-up starts to drain everybody's health.

Chapters
0:00 Intro and the countdown
0:17 Every man for himself
0:57 Hurry up
1:21 The last man standing
1:37 Team variant and revives
1:57 More lives, best of the map

How it works
- Everybody spawns during a short countdown; nobody can hurt anybody yet
- Then the round runs and nobody respawns: one life per round by default
- Free-for-all: your own team is a rival too, and such a kill is a normal kill
- The round line shows the round, how many players are left and the clock
- Out of lives: you spectate until the round ends
- Hurry-up: late in the round everybody still standing loses health, a little more every 10 seconds, so nobody can hide it out
- The last player standing wins the round; the most round wins take the map
- Team variant: the last team with a player standing wins, and a medic has 10 seconds to revive a downed team mate
- Admins can give 1 to 10 lives per round, set the weapons, the clocks and the number of rounds
- Server admins: vg_mode lms or /callvote mode lms

Get VanguardMod (free)
Website: https://vanguardmod.com
Download: https://github.com/vanguardmod/vanguard-mod/releases
Manual (English and German, PDF and HTML): https://github.com/vanguardmod/vanguard-manual/releases
Discord: https://vanguardmod.com/discord
GitHub: https://github.com/vanguardmod

Recorded in game with VanguardMod v0.24.1 on oasis and goldrush, with Omni-Bot players.

Music: wahke – Last Heartbeat

VanguardMod is a community project, not affiliated with the owners of Wolfenstein: Enemy Territory.

#Wolfenstein #EnemyTerritory #ETLegacy
```

## Tags

```
VanguardMod, Last Man Standing, LMS, battle royale, free for all, FFA, one life, survival, elimination, Wolfenstein Enemy Territory, Enemy Territory, ET Legacy, ETLegacy, Wolfenstein, W:ET, ET mod, game mode, retro FPS, WW2 shooter, free FPS
```

## Settings

| Field | Value |
|---|---|
| File | [`lms-gameplay.mp4`](lms-gameplay.mp4) (1920x1080, 2:19.8, music only; the same file as `videos/lms-gameplay.mp4`) |
| Thumbnail | [`lms-gameplay-thumbnail.png`](lms-gameplay-thumbnail.png) (1280x720) |
| Playlist | Game modes |
| Category | Gaming |
| Audience | No, it's not made for kids |
| Language (video + title/description) | English |
| Licence | Standard YouTube Licence |
| Upload order | 7 of 11 (after Trickjump) |

## End screen and cards

- End screen (last 5-20 s, over the end card from 2:12): "Subscribe"
  and "Playlist: Game modes" (or the trailer).
- Card at 1:37 (team variant): link to the Trickjump video (uploaded
  just before this one).

## Chapters

Already in the description above (YouTube makes the chapters from its timestamps); here only to check them after the upload:

```
0:00 Intro and the countdown
0:17 Every man for himself
0:57 Hurry up
1:21 The last man standing
1:37 Team variant and revives
1:57 More lives, best of the map
```

## Thumbnail (how it was made)

`lms-gameplay-thumbnail.png`, 1280x720, made with
`tools/video/youtube_art.py` (the same look as the other thumbnails):
the banner "[BOT]Newbie IS THE LAST MAN STANDING" under the oasis
awning, "next round in 8" below it. The still is taken from the
English RENDER (vg-lms-ffa-en.mkv at 157.6 s = 1:33.4 of the video),
not from the finished video: in the video the caption THE LAST MAN
STANDING lies over that shot. Big word "LAST MAN STANDING", red bar
"NEW GAME MODE". For `THUMBS` in youtube_art.py the still needs that
render (or a caption-free export of the shot).
