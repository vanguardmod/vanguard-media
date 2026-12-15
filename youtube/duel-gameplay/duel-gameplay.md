# 1v1 Duel gameplay

<!-- Metadata for the YouTube upload of videos/duel-gameplay.mp4 (EN).
     Plain text only (YouTube rejects < and >). Chapters from the beat
     grid of the cut (cut list CUT_DUEL of trailer_music.py; that list and
     the beat file are not in tools/video/ yet; beats of the song
     "High Noon Arena": bar n starts at 0.80 + n x 1.714 s): bar 4 the
     countdown (0:07), bar 17 rounds and the round clock (0:29), bar 30
     the queue (0:52), bar 46 the deciding kill and the winner stays
     (1:19), bar 53 montage (1:31), end card bar 62 (1:47); first at
     0:00, at least three, each at least 10 s apart (bar 22, the round
     clock at 0:38, is only 9 s after 0:29 and is part of that chapter).
     1v1 Duel is a stable mode (since mod v0.21.0); the footage is from
     the public v0.24.1 release, bots only. Music: "High Noon Arena"
     by wahke (own song, rights with him). -->

Everything for this upload is in this folder: the video [`duel-gameplay.mp4`](duel-gameplay.mp4) (English, 1080p) and the thumbnail [`duel-gameplay-thumbnail.png`](duel-gameplay-thumbnail.png). Copy each grey block below into YouTube Studio as it is.

## Title (77 characters)

```
1v1 Duel in Wolfenstein: Enemy Territory | VanguardMod game mode (ET: Legacy)
```

## Description (chapters included)

```
1v1 Duel is a game mode of VanguardMod, a mod for Wolfenstein: Enemy Territory built on ET: Legacy. Two players fight, one on one, with the same weapons and full health; everybody else waits in the queue. The last one standing wins the round, the first to 5 round wins takes the duel, and the winner stays for the next challenger.

Chapters
0:00 Intro
0:07 Face to face: the countdown
0:29 Rounds, round banners and the round clock
0:52 The queue
1:19 The deciding kill, the winner stays
1:31 Montage

How it works
- Two players duel, one on the Axis, one on the Allies; everybody else spectates
- /duel joins the queue (and tells your place), /leave leaves it; joining a team puts you into the queue
- Every round both spawn far apart with full health and the same loadout, held in place by a 3-second countdown, then FIGHT
- The last one standing wins the round; when the round clock (2 minutes) runs out, more health wins
- First to 5 round wins takes the duel
- The winner stays and the next player in the queue challenges him (or both rotate, if the admin wants)
- Loadout: SMG by default, or pistol, knife, rifle, sniper, MG ...; nobody picks up weapons
- The HUD shows both names, the score, the clock and who is next
- Omni-Bot players queue and duel like everybody else
- Server admins: vg_mode duel or /callvote mode duel

Get VanguardMod (free)
Website: https://vanguardmod.com
Download: https://github.com/vanguardmod/vanguard-mod/releases
Manual (English and German, PDF and HTML): https://github.com/vanguardmod/vanguard-manual/releases
Discord: https://vanguardmod.com/discord
GitHub: https://github.com/vanguardmod

Recorded in game with VanguardMod v0.24.1 on goldrush and radar, with Omni-Bot players.

Music: wahke – High Noon Arena

VanguardMod is a community project, not affiliated with the owners of Wolfenstein: Enemy Territory.

#Wolfenstein #EnemyTerritory #ETLegacy
```

## Tags

```
VanguardMod, 1v1 Duel, duel, 1v1, one on one, arena, queue, winner stays, Wolfenstein Enemy Territory, Enemy Territory, ET Legacy, ETLegacy, Wolfenstein, W:ET, ET mod, game mode, retro FPS, WW2 shooter, free FPS
```

## Settings

| Field | Value |
|---|---|
| File | [`duel-gameplay.mp4`](duel-gameplay.mp4) (1920x1080, 1:52.4, music only; the same file as `videos/duel-gameplay.mp4`) |
| Thumbnail | [`duel-gameplay-thumbnail.png`](duel-gameplay-thumbnail.png) (1280x720) |
| Playlist | Game modes |
| Category | Gaming |
| Audience | No, it's not made for kids |
| Language (video + title/description) | English |
| Licence | Standard YouTube Licence |
| Upload order | 8 of 11 (after Last Man Standing) |

## End screen and cards

- End screen (last 5-20 s, over the end card from 1:47): "Subscribe"
  and "Playlist: Game modes".
- Card at 0:52 (the queue): link to the Last Man Standing video once it
  is public.

## Chapters

Already in the description above (YouTube makes the chapters from its timestamps); here only to check them after the upload:

```
0:00 Intro
0:07 Face to face: the countdown
0:29 Rounds, round banners and the round clock
0:52 The queue
1:19 The deciding kill, the winner stays
1:31 Montage
```

## Thumbnail (how it was made)

`duel-gameplay-thumbnail.png`, 1280x720, in the look of
`tools/video/youtube_art.py` (the same look as the other thumbnails):
the round line "1v1 Duel [BOT]Chimichanga 0 : 0 [BOT]Chan first to 5"
and the queue line "next: [BOT]Missnrun" on goldrush, a muzzle flash in
the foreground. Big word "1V1 DUEL", red bar "NEW GAME MODE". The still
is taken from the English RENDER of take a (vg-duel-a-en.mkv), not from
the finished video, so no video caption lies over it.
