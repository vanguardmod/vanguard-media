# videos

Short feature clips (15–40 s) and a trailer (~80 s) for the project READMEs and community
posts. MP4 (H.264 High, yuv420p, `+faststart`, AAC), small enough to
play straight from GitHub. Each clip has a poster `<name>.png`
(1280x720, one frame of the clip) next to it. `-de` = German UI.
Game sound only, no music.

How the clips are made (rig, demo render, live capture, encoding):
[`tools/video/README.md`](../tools/video/README.md). Each clip has its
recipe script `tools/video/clip_*.py`.

**Deutsch:** Kurze Feature-Clips (15–40 s) und ein Trailer (~80 s) für die READMEs und die
Community. `-de` = deutsche Oberfläche. Wie sie entstehen:
[`tools/video/README.md`](../tools/video/README.md).

All clips: mod **v0.19.0** (built from the release tag, version label
v0.19.0, no DEVELOPMENT BUILD tag), map oasis, Omni-Bots, test client
`VGTester`, recorded 2026-12-07. Every clip was checked one frame per
second (check sheet) and at full size where text matters: no console, no
cursor, no debug text, only bot names and `VGTester`, no IP address other
than the loopback `127.0.0.1:27977` of the rig server (browser detail
panel, ESC overview, SERVER INFO). The server browser shows only the
FAVORITES tab with the rig server; never the INTERNET tab.

| File | Shows | Length / size | Recipe / capture | Cvars |
|---|---|---|---|---|
| `fun-modes-gun-game.mp4` | Gun Game: the step HUD ("Step n/4 … next … Leader"), four kills climb MP40 → FG42 → Panzerfaust → knife, the red LAST STEP announcement, "VGTester WINS THE ROUND" round banner | 25.7 s, 6.2 MB, 1920x1080 | `clip_gungame.py`, demo render | `vg_mode gungame`, `vg_mode_gungame_killsperstep 1`, `…_knifesteal 1`, `…_ladder mp40 fg42 panzer knife`, 3 Allied bots |
| `fun-modes-gun-game-de.mp4` | the same demo in German ("Du hast [BOT]… getötet", "VGTester GEWINNT DIE RUNDE") | 25.6 s, 6.2 MB, 1920x1080 | same demo, `--lang de` | as above |
| `fun-modes-trip-mine.mp4` | Trip mine: an engineer places it, arms it with the pliers (progress bar, "Trip mine armed."), the red wire appears, an Allied bot walks into it, blast and kill | 15.1 s, 3.2 MB, 1920x1080 | `clip_tripmine.py`, demo render | `vg_fun_tripmines 1`, `vg_fun_tripmines_pliers 1`, `…_arm 2000`; `cg_drawCrosshairNames 0` |
| `fun-modes-trip-mine-de.mp4` | the same demo in German ("Stolperdraht-Mine scharf gemacht", "Du hast [BOT]Grog getötet"); the XP line "splash kill" is still English in the mod | 15.1 s, 3.2 MB, 1920x1080 | same demo, `--lang de` | as above |
| `fun-modes-hns-hidecam.mp4` | Hide 'n Seek hide phase (new hide banner), the hider crouches, F5 → hider cam with its hint and the visibility meter ("Visibility: low"), zoom out, one turn around the body, F5 back | 20.5 s, 4.0 MB, 1280x720 | `clip_hns.py`, live capture, server `timescale 0.6` | `vg_mode hns`, `vg_fun_hns_hidecam 1`, `…_hidetime 60` |
| `fun-modes-hns-hidecam-de.mp4` | the same in German, separate take ("VERSTECK-KAMERA", "Sichtbarkeit: niedrig") | 20.8 s, 3.9 MB, 1280x720 | `clip_hns.py --lang de`, live, `timescale 0.6` | as above |
| `menus-walkthrough.mp4` | Main menu "server hub" (FUN card live with the rig server through a test copy of `ui/vg_official_servers.txt`, CUP / INSANITY COMING SOON, news, Discord, status), PLAY (key A) → server browser, FAVORITES tab with the rig server as the only favourite and its detail panel, back, key 1 joins → in game the ESC menu overview, VOTE (key V), SERVER INFO (key S). Keys only, no clicks | 20.3 s, 2.4 MB, 1280x720 | `clip_menus.py`, live capture | `cl_lang en`, `db_mode 0`, favourite `127.0.0.1:27977` |
| `menus-walkthrough-de.mp4` | the same in German with the German letter keys (SPIELEN = S, SERVER-INFO = S); without the vote page: in v0.19.0 the German ABSTIMMEN key A goes to the hidden ADMIN button | 22.9 s, 2.0 MB, 1280x720 | `clip_menus.py --lang de`, live | `cl_lang de`, as above |
| `chat-styles.mp4` | The new chat: bots write in all / team / fireteam chat (look B, the default, while playing), VGTester opens the team bar and types (look C, the window with channel tabs, while typing), then the same messages in look A (rows), B (minimal) and C (window), switched off-camera with `cg_vgChatStyle 1/2/3` | 36.3 s, 7.0 MB, 1280x720 | `clip_chat.py`, live, `timescale 0.4`, bots talk through the rig-only `/bot vgsay` command | `cg_vgChatStyle 1/2/3`, `cg_vgChatStyleTyping 3`, `cg_teamChatTime 8000`, HUD `vgvideochat` (popups hidden) |
| `chat-styles-de.mp4` | the same in German (bot lines and the typed line in German) | 38.6 s, 8.2 MB, 1280x720 | `clip_chat.py --lang de` | as above |
| `trailer.mp4` | Trailer: title card (logo, "VanguardMod - a mod for ET: Legacy"), then section cards and pieces of the clips above (server hub + browser + ESC menu, Gun Game, trip mine, Hide 'n Seek, chat), end card "vanguardmod.com". Game sound only, no music; card texts only say what the clips show | 80.6 s, 12.8 MB, 1920x1080 | `trailer.py --lang en` | – |
| `trailer-de.mp4` | the same with German cards and the German clips | 80.6 s, 12.7 MB, 1920x1080 | `trailer.py --lang de` | – |

## Music trailer

| File | Shows | Length / size | Recipe | Music |
|---|---|---|---|---|
| `trailer-music.mp4` | Trailer cut to the beat of the music (150 BPM; every cut on a beat): title card, bot battles (Gun Game rounds of 12 Omni-bots on oasis and goldrush, watched as a spectator), server hub and browser, trip mine (the blast on a downbeat), Gun Game race with the round banner, hider cam, the new chat (the window opens on a downbeat), end card with vanguardmod.com and the music credit. Captions in English | 2:04.8 (the track's length), 43.7 MB, 1920x1080 | `trailer_music.py cut` (cut list `CUT_EN`, analysis `trailer_music_beats.json`); extra footage `clip_battle.py` | music only |
| `trailer-music-de.mp4` | the same with German captions and cards and the German clips | 2:04.8, 43.7 MB, 1920x1080 | `trailer_music.py cut --lang de` | music only |
| `trailer-music-720p.mp4` | 720p copy of `trailer-music.mp4` for phones and the player site (the site plays it on every screen) | 2:04.8, 24.6 MB, 1280x720 | encoded once from the 1080p file, see below | music only |
| `trailer-music-de-720p.mp4` | 720p copy of `trailer-music-de.mp4` | 2:04.8, 24.6 MB, 1280x720 | as above | music only |

**Player site:** <https://vanguardmod.github.io/vanguard-media/> (EN) and
<https://vanguardmod.github.io/vanguard-media/de/> (DE), GitHub Pages built from
`site/` by `.github/workflows/pages.yml`. GitHub's file page does not play
an MP4 on a phone, so the READMEs link the player. It plays the 720p
copies; the 1080p files are download links into this repository (a Pages
site may be at most 1 GB, so the build copies only the files the pages
reference); the clips above are playable there too.

The 720p copies were made once by hand with the bundled ffmpeg of
imageio-ffmpeg (two-pass, so the size is predictable; a CRF 22 encode came
out larger than the 1080p original because the footage is busy):

```
ffmpeg -i trailer-music.mp4 -c:v libx264 -preset slow -b:v 1400k -pass 1 -vf scale=1280:-2 -an -f null /dev/null
ffmpeg -i trailer-music.mp4 -c:v libx264 -preset slow -b:v 1400k -pass 2 -vf scale=1280:-2 -pix_fmt yuv420p \
       -c:a aac -b:a 160k -movflags +faststart trailer-music-720p.mp4
```

Re-make them whenever the 1080p trailer changes; CI does not re-encode.

Footage: mod v0.19.0 (clips above; the bot battles recorded 2026-12-07
with a v0.19.0 build). A variant with short game-sound accents under the
music can be built with `--sfx`; it is not published.

**Music licence:** "Trap Epic" by Anton Vlasov,
[Pixabay track page](https://pixabay.com/music/trap-trap-epic-15586/), used under the
[Pixabay Content License](https://pixabay.com/service/license-summary/) (use in videos allowed, no attribution
required; credited on the end card anyway). The repository's notice
(README) covers our own footage and text in these videos only, not the
music. The track itself is not in this repository.

**Deutsch:** Musik-Trailer im Takt der Musik (EN/DE). Musik: "Trap Epic"
von Anton Vlasov (Pixabay, Pixabay Content License); die Lizenzhinweise
des Repos gelten nur für unser eigenes Bildmaterial, nicht für die Musik.
`-720p` = kleinere Kopie fürs Handy. Abspielen im Browser (auch auf dem
Handy): <https://vanguardmod.github.io/vanguard-media/de/>.

## Trailer Frontline Rising

All ten game modes in one trailer, cut to the beat of "Frontline Rising"
by wahke. No version number on screen (owner decision: the trailer
should not age with the next release).

| File | Shows | Length / size | Recipe | Music |
|---|---|---|---|---|
| `trailer-frontline.mp4` | Game modes trailer cut to the beat (140 BPM; every cut on a beat): title card ("a mod for ET: Legacy"), one shot per hit in the intro, the classic modes with captions (Gun Game, Hide 'n Seek, One in the Chamber, Zombie, Trickjump), then Last Man Standing, 1v1 Duel and a trip mine whose blast lands on the drop, then Freeze Tag (freeze, thaw), Juggernaut (the crown, the heavy weapon) and Blueprint (pliers, hauling parts home), a one-bar montage of all modes, the final chorus with every mode's win banner, end card with vanguardmod.com and the music credit. With HUD; bots only | 3:09.6 (the song's length), 69.8 MB, 1920x1080 | `trailer_music.py cut --cut v025 --destray`: the pieces are windows already used and checked in the gameplay videos above (each window's length is checked at cut time); the cut list and its beat file are not in `tools/video/` yet | music only |
| `trailer-frontline-de.mp4` | the same with German captions and the German game HUD where the source videos have it (Last Man Standing, 1v1 Duel, Trickjump, One in the Chamber, Freeze Tag, Juggernaut, Blueprint, trip mine); the Gun Game, Zombie and Hide 'n Seek pieces show the English banners of their German source videos | 3:09.6, 69.8 MB, 1920x1080 | `trailer_music.py cut --cut v025 --lang de --destray` | music only |
| `trailer-frontline-720p.mp4` | 720p copy of `trailer-frontline.mp4` for phones and the player site (the site plays it on every screen) | 3:09.6, 28.2 MB, 1280x720 | two passes at 1050 kbit/s + AAC 128 kbit/s, otherwise the recipe of the music trailer above | music only |
| `trailer-frontline-de-720p.mp4` | 720p copy of `trailer-frontline-de.mp4` | 3:09.6, 28.2 MB, 1280x720 | as above | music only |

Footage: the frame-checked takes of the gameplay videos in this folder
(Juggernaut, Blueprint and Freeze Tag from v0.25.0 pre-release builds,
Trickjump, Last Man Standing and 1v1 Duel from v0.24.1, the older modes
and the trip mine from their published videos and clip), all bots,
nothing staged. In the trip mine piece the recording player's name in
the kill line is painted over (only the bot's name is left). Single
stray demo frames are replaced at cut time (`--destray`). Checks, EN and
DE: every frame (frame difference), a contact sheet of every piece, a
sheet of the text areas once per second: no console, menus, cursor, chat
caret, build or version tag, admin lines or debug text; only bot names
and the modes' own lines.

**Music:** "Frontline Rising" by wahke, the project owner, who holds the
rights; credited on the end card ("Music: wahke – Frontline Rising"). The
song is in this video only, not as a separate file.

**Deutsch:** Alle zehn Spielmodi in einem Trailer im Takt der Musik
(EN/DE, 3:09.6, nur Bots): die Klassiker, Last Man Standing, 1v1 Duell,
Stolperdraht-Mine und die neuesten Modi Freeze Tag, Juggernaut und
Blueprint, zum Schluss der Sieg jedes Modus. Die deutsche Fassung hat
deutsche Texte und, wo die Quellvideos es haben, das Spiel-HUD auf
Deutsch. Musik: "Frontline Rising" von wahke (eigener Song des
Projektinhabers). `-720p` = kleinere Kopie fürs Handy. Abspielen im
Browser: <https://vanguardmod.github.io/vanguard-media/de/#trailer-frontline>.

## Cinematic trailer Last Light Over Oasis

A cinematic trailer, cut to "Last Light Over Oasis" by wahke: slow-motion
shots of all ten game modes and the classic objective game, English text
cards ("ONE MOD." / "TEN WAYS TO FIGHT." …), two drops, end card with
vanguardmod.com and the music credit. No version number on screen
(owner decision: the trailer is timeless). One cut only: the cards are
English and the same file serves English and German visitors (owner
decision 2026-12-15). It is the full-screen intro trailer of
vanguardmod.com (the website fetches it at deploy time, pinned by
sha256).

| File | Shows | Length / size | Recipe | Music |
|---|---|---|---|---|
| `trailer-cinematic.mp4` (**release asset**, not in git) | the trailer as above, web encode of the 1080p50 master | 2:54.4, 92.4 MB, 1920x1080, 50 fps | x264 High, two passes at 4000 kbit/s (peaks up to 7 Mbit/s, buffer 14 Mbit), GOP 2 s, AAC 192 kbit/s, `+faststart`, metadata stripped | music only |
| `trailer-cinematic.png` | poster: the opening shot, the oasis village at dawn (no HUD, no text, no names) | 1920x1080, 0.9 MB | frame at 0:03.0 of the master, 256-colour palette (dithered) | – |

**Why a release asset:** the full-length 1080p50 trailer is too big to
keep comfortably in git (GitHub warns above 50 MB and refuses files over
100 MB). The video is therefore an asset of the release
[`trailer-cinematic-2`](https://github.com/vanguardmod/vanguard-media/releases/tag/trailer-cinematic-2)
of this repository: <https://github.com/vanguardmod/vanguard-media/releases/download/trailer-cinematic-2/trailer-cinematic.mp4>.
SHA-256 `0d86a6f75627046f2d77127f1d9ba03efb340ecf9ee7c79b8e70d70847b1c751`.
It is kept below 100 MB on purpose: the website commits the file to its
deploy branch, and GitHub refuses a push with a file over 100 MB there.
The first encode, release `trailer-cinematic-1` (CRF 22, 132.6 MB), was
too big for that and is superseded; nothing uses it. A new encode gets a
new release tag (`trailer-cinematic-3`, …); the asset of an existing tag
is never replaced, because the website pins it by hash.

Footage: in-game recordings with Omni-Bots only, rendered at a high
frame rate for the slow motion; text cards, logo and end card added in
the edit. The poster frame was checked at full size.

**Music:** "Last Light Over Oasis" by wahke, the project owner, who
holds the rights; credited on the end card ("Music: wahke – Last Light
Over Oasis"). The song is in this video only, not as a separate file.

**Deutsch:** Ein Kino-Trailer im Takt von "Last Light Over Oasis" von
wahke (eigener Song des Projektinhabers): Zeitlupen-Szenen aus allen
zehn Spielmodi, englische Texttafeln, Endtafel mit vanguardmod.com und
dem Musik-Credit; eine Fassung für Englisch und Deutsch. Er ist der
Vollbild-Intro-Trailer von vanguardmod.com. Das Video ist größer als
100 MB und liegt deshalb nicht im Git, sondern als Release-Asset
(`trailer-cinematic-2`, Link oben); das Poster liegt hier.

## Hide 'n Seek gameplay video

| File | Shows | Length / size | Recipe | Music |
|---|---|---|---|---|
| `hns-gameplay.mp4` | The Hide 'n Seek game mode cut to the beat (101.6 BPM; every cut on a beat): title card, captions explain the rules - the hiders run off with knives ("HIDE!"), the seeker's blindfold counts down ("THE SEEKERS WAIT") and lifts exactly on the first drop, the hunt ("SEEK!"), the F5 hider cam and the visibility meter, a seeker at the hider's window whose shot lands on the second drop, finds, "THE SEEKERS WIN", "THE HIDERS WIN" ("SURVIVE") on the third drop, end card with vanguardmod.com and the music credit. Captions in English; with and without HUD; oasis and adlernest_hns, bots only | 1:32.7 (the track's length), 31.6 MB, 1920x1080 | `trailer_music.py cut --cut hns` (cut list `CUT_HNS`, analysis `tools/video/trailer_music_beats_hns.json`); footage `clip_hnsround.py` (bot rounds as spectator demos, rendered with `render.py --stream`), `clip_hnslive.py` (live hider take, `--seeker` take) | music only |
| `hns-gameplay-de.mp4` | the same with German cards and captions (the mod's own words: VERSTECKEN, VERSTECK DICH!, SUCHE!, VERSTECK-KAMERA, SICHTBARKEIT, ÜBERLEBT); the game HUD in the footage stays English | 1:32.7, 31.6 MB, 1920x1080 | `trailer_music.py cut --cut hns --lang de` | music only |
| `hns-gameplay-720p.mp4` | 720p copy of `hns-gameplay.mp4` for phones and the player site (the site plays it on every screen) | 1:32.7, 20.4 MB, 1280x720 | encoded once from the 1080p file, see below | music only |
| `hns-gameplay-de-720p.mp4` | 720p copy of `hns-gameplay-de.mp4` | 1:32.7, 20.5 MB, 1280x720 | as above | music only |

Footage: mod v0.19.1 (built from the release tag), recorded 2026-12-07 on
the video rig with Omni-bots and VGTester only. Bots do not hide on
purpose (Omni-bot runs its map goals), so the bot hiders flee; the near
miss at the window is staged (a seeker bot put outside the window with
`vg_funtest tp`, he walks and shoots on his own). Every second checked.
Owner-approved 2026-12-07.

The 720p copies (one CRF pass with a bitrate cap; the footage is calmer
than the music trailer's, so CRF 23 stays well under 30 MB):

```
ffmpeg -i hns-gameplay.mp4 -vf scale=1280:720:flags=lanczos -c:v libx264 -preset slow -crf 23 \
       -maxrate 2200k -bufsize 4400k -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart hns-gameplay-720p.mp4
```

**Music licence:** "The Moment of Truth" (Hard Trap Beat, long version)
by Elijah K, [Pixabay track page](https://pixabay.com/music/trap-the-moment-of-truth-hard-trap-beat-x27long-versionx27-639055/) (id 639055), used under the
[Pixabay Content License](https://pixabay.com/service/license-summary/) (use in videos allowed, no attribution
required; credited on the end card anyway). The repository's notice
(README) covers our own footage and text in these videos only, not the
music. The track itself is not in this repository.

**Deutsch:** Der Spielmodus Verstecken (Hide 'n Seek) im Takt der Musik
(EN/DE, 1:32.7, Mod v0.19.1, nur Bots). Musik: "The Moment of Truth" von
Elijah K (Pixabay, Pixabay Content License); die Lizenzhinweise des Repos
gelten nur für unser eigenes Bildmaterial, nicht für die Musik. `-720p` =
kleinere Kopie fürs Handy. Abspielen im Browser:
<https://vanguardmod.github.io/vanguard-media/de/#hide-n-seek>.

## Zombie gameplay video

| File | Shows | Length / size | Recipe | Music |
|---|---|---|---|---|
| `zombie-gameplay.mp4` | The Zombie game mode cut to the beat (130.4 BPM; every cut on a bar): title card, then captions explain the rules - the countdown while everybody is human ("SPREAD OUT"), patient zero picked exactly on the first drop ("PATIENT ZERO"; HUD "Humans 10 : 4 Zombies"), green-tinted zombies with claws only ("ZOMBIES"), knife infections ("INFECTION"), the humans shooting back ("HUMANS"), "THE ZOMBIES WIN THE ROUND" ("NOBODY LEFT"), the "LAST HUMAN" alert after the breakdown and his "THE HUMANS SURVIVE" ("SURVIVE"), a new countdown, fast cuts, a second "THE HUMANS SURVIVE", end card with vanguardmod.com and the music credit. With HUD (the "Humans n : n Zombies" line is part of the subject); oasis, goldrush and radar, bots only | 2:07.1 (the track's length), 46.7 MB, 1920x1080 | `trailer_music.py cut --cut zombie` (cut list `CUT_ZOMBIE`, analysis `tools/video/trailer_music_beats_zombie.json`); footage `clip_zombieround.py` (bot rounds as spectator demos, rendered with `render.py --stream`) | music only |
| `zombie-gameplay-de.mp4` | the same with German cards and captions (VERTEILT EUCH, PATIENT NULL, INFEKTION, MENSCHEN, KEINER MEHR ÜBRIG, LETZTER MENSCH, ÜBERLEBT); the game HUD in the footage stays English | 2:07.1, 46.7 MB, 1920x1080 | `trailer_music.py cut --cut zombie --lang de` | music only |
| `zombie-gameplay-720p.mp4` | 720p copy of `zombie-gameplay.mp4` for phones and the player site (the site plays it on every screen) | 2:07.1, 24.9 MB, 1280x720 | encoded once from the 1080p file, see below | music only |
| `zombie-gameplay-de-720p.mp4` | 720p copy of `zombie-gameplay-de.mp4` | 2:07.1, 24.9 MB, 1280x720 | as above | music only |

Footage: mod v0.20.0 (server ZIP qagame + `vanguard_v000.020.000.pk3` from
the release, no DEVELOPMENT BUILD tag), recorded 2026-12-08 on the video
rig with 14 Omni-bots and VGTester (spectator) only:
`clip_zombieround.py --first 4 --damage 80 --roundtime 75 --rounds 3` on
oasis, goldrush and radar. Bot zombies are weak hunters (Omni-bot runs its
map goals), so the take uses four patient zeros and a stronger knife;
the patient-zero centre print goes to that player only, so the caption
explains the pick. Not used: goldrush round 3, where a zombie bot used the
tank's mounted MG (a mode bug, reported). Every second checked (no
console, cursor, chat caret, DEVELOPMENT BUILD tag, admin/rcon lines,
fireteam prompts or third-party server names; only bots in the chat).
Owner saw the EN preview and approved it 2026-12-08.

The 720p copies: the busy zombie footage does not fit under 30 MB with
the one-pass CRF 23 recipe of the Hide 'n Seek video (35 MB), so two
passes at a fixed 1400 kbit/s (~25 MB for 2:07):

```
ffmpeg -i zombie-gameplay.mp4 -vf scale=1280:720:flags=lanczos -c:v libx264 -preset slow -b:v 1400k \
       -pass 1 -an -f null /dev/null
ffmpeg -i zombie-gameplay.mp4 -vf scale=1280:720:flags=lanczos -c:v libx264 -preset slow -b:v 1400k \
       -pass 2 -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart zombie-gameplay-720p.mp4
```

**Music licence:** "Gaming Stream (Arcade Session)" by Alex Morgan,
from [Pixabay](https://pixabay.com/music/synthwave-gaming-stream-arcade-session-578484/), used under the
[Pixabay Content License](https://pixabay.com/service/license-summary/) (use in videos allowed, no attribution
required; credited on the end card anyway). The
repository's notice (README) covers our own footage and text in these
videos only, not the music. The track itself is not in this repository.

**Deutsch:** Der Spielmodus Zombie im Takt der Musik (EN/DE, 2:07.1, Mod
v0.20.0, nur Bots). Musik: "Gaming Stream (Arcade Session)" von Alex
Morgan (Pixabay, Pixabay Content License); die Lizenzhinweise des Repos
gelten nur für unser eigenes Bildmaterial, nicht für die Musik. `-720p` =
kleinere Kopie fürs Handy. Abspielen im Browser:
<https://vanguardmod.github.io/vanguard-media/de/#zombie>.

## Gun Game gameplay video

| File | Shows | Length / size | Recipe | Music |
|---|---|---|---|---|
| `gungame-gameplay.mp4` | The Gun Game mode cut to the beat (100 BPM; every cut on a beat, step-ups and banners on bars): title card, the countdown and "GUN GAME: go!" ("ONE KILL, NEXT WEAPON"), then the climb up a 10-step ladder seen over the leader's shoulder - Thompson, MP40, Sten ("YOUR STEP": the HUD line "Step n/10 weapon next: ... Leader: ..."), FG42, Browning ("THE LADDER"), Bazooka with a killing spree, flamethrower, rifle grenade, a double kill with explosions ("DOUBLE KILL!"), akimbo pistols; the middle of the ladder at dusk and in the snow; "LAST STEP" with the knife exactly on the second drop ("LAST STEP: THE KNIFE"), the knife hunt, "[BOT]Hitnrun WINS THE ROUND" ("FIRST THROUGH THE LADDER") and a second banner, end card with vanguardmod.com and the music credit. With HUD (the step line is the subject); oasis, goldrush and fueldump, bots only | 2:20.4 (the track's length), 49.6 MB, 1920x1080 | `trailer_music.py cut --cut gungame` (cut list `CUT_GUNGAME`, analysis `tools/video/trailer_music_beats_gungame.json`); footage `clip_gungameround.py` (bot rounds as spectator demos, rendered with `render.py --stream`) | music only |
| `gungame-gameplay-de.mp4` | the same with German cards and captions (EIN KILL, NÄCHSTE WAFFE / DEINE STUFE / DIE LEITER / DOPPEL-KILL! / LETZTE STUFE: DAS MESSER / ALS ERSTER DURCH DIE LEITER); the game HUD in the footage stays English | 2:20.4, 49.6 MB, 1920x1080 | `trailer_music.py cut --cut gungame --lang de` | music only |
| `gungame-gameplay-720p.mp4` | 720p copy of `gungame-gameplay.mp4` for phones and the player site (the site plays it on every screen) | 2:20.4, 27.7 MB, 1280x720 | two passes at 1400 kbit/s, the recipe of the Zombie video above | music only |
| `gungame-gameplay-de-720p.mp4` | 720p copy of `gungame-gameplay-de.mp4` | 2:20.4, 27.7 MB, 1280x720 | as above | music only |

Footage: mod v0.20.1 (server ZIP qagame + `vanguard_v000.020.001.pk3` from
the release, no DEVELOPMENT BUILD tag), recorded 2026-12-08 on the video
rig with Omni-bots and VGTester (spectator) only:
`clip_gungameround.py` with its default ladder `thompson mp40 sten fg42 mg
panzer flamer riflenade akimbo knife`, multikill / spree announcements
(`vg_fun_sprees 3`, centre print), on oasis (12 bots), goldrush (16 bots)
and fueldump (12 bots; only the first 160 s rendered - the race on the
big map was slow). VGTester follows the leader, so the HUD line counts
his steps up. The step-up popup ("Gun Game: step n of 10") goes to that
player only and is not in a spectator demo; the captions say it.

**Knife finish (staged):** Omni-bots with only a knife hardly ever land a
stab (first take: four bots on the knife step for 200 s, no knife kill),
so after 25 s on the knife step the recipe puts the nearest enemy right
in front of the bot and, if he does not stab within 1.5 s, deals the kill
as his knife kill (`vg_funtest hurt`, the same code path as a real stab).
The teleport is a jump in his view; the video cuts after it. Everything
else is the bots' own play. Not used: most flamethrower-step shots (Omni-bots on
that step often hold the knife while the HUD says "Flamethrower"; reported
as a possible mode/bot issue), scope views
that are almost black, a teamkill line on goldrush. Every second checked
(no console, cursor, chat caret, DEVELOPMENT BUILD tag, admin/rcon lines,
fireteam prompts or third-party server names; only bots on screen).
Captions sit in the middle of the picture (`'cappos': 'mid'`), so they
never cover the Gun Game HUD line at the top centre.
Owner saw the EN preview and approved it 2026-12-08.

**Music licence:** "Gaming Music" by ikoliks_aj,
[Pixabay track page](https://pixabay.com/music/video-games-gaming-gaming-music-614619/) (id 614619), used under the
[Pixabay Content License](https://pixabay.com/service/license-summary/) (use in videos allowed, no attribution
required; credited on the end card anyway). The repository's notice
(README) covers our own footage and text in these videos only, not the
music. The track itself is not in this repository.

**Deutsch:** Der Spielmodus Gun Game im Takt der Musik (EN/DE, 2:20.4, Mod
v0.20.1, nur Bots): die Waffenleiter Stufe für Stufe, Doppel-Kills, die
letzte Stufe mit dem Messer und das Rundenbanner. Den letzten Messer-Kill
hilft das Aufnahme-Skript nach (Bots treffen mit dem Messer kaum; siehe
oben). Musik: "Gaming Music" von ikoliks_aj
([Pixabay](https://pixabay.com/music/video-games-gaming-gaming-music-614619/), Pixabay Content License); die
Lizenzhinweise des Repos gelten nur für unser eigenes Bildmaterial, nicht
für die Musik. `-720p` = kleinere Kopie fürs Handy. Abspielen im Browser:
<https://vanguardmod.github.io/vanguard-media/de/#gungame>.

## One in the Chamber gameplay video

| File | Shows | Length / size | Recipe | Music |
|---|---|---|---|---|
| `oitc-gameplay.mp4` | The One in the Chamber mode cut to the beat (113.3 BPM; every cut on a beat, kills and banners on bars): title card, the countdown with the mode's rule line ("ONE BULLET": a knife and a pistol with one bullet, every man for himself), then on the first drop a pistol kill ("ONE HIT, ONE KILL"), the bullet back after a kill ("BULLET BACK"), the knife once the chamber is empty ("MISSED?"), a bot with seven kills ("LIVES, BULLETS, KILLS": the HUD lines "round N  X of Y left  m:ss" and "Lives n  Bullets n  Kills n"), a crowd at a door, knife melee and a pistol kill up close at dusk; in the breakdown the hurry-up with its red vignette ("HURRY UP"); on the second drop kill streaks, "... is out of lives" ("THREE LIVES"), the last players, "[BOT]Ivor WINS THE ROUND" ("LAST ONE STANDING") and a second banner, end card with vanguardmod.com and the music credit. With HUD (the mode's lines are the subject); oasis and goldrush, bots only | 2:01.4 (the track's length), 43.6 MB, 1920x1080 | `trailer_music.py cut --cut oitc` (cut list `CUT_OITC`, analysis `tools/video/trailer_music_beats_oitc.json`); footage `clip_oitcround.py` (bot rounds as spectator demos), rendered in 1080p only in the windows the cut uses (`render.py --seek --length --stream`) | music only |
| `oitc-gameplay-de.mp4` | the same with German cards and captions (EINE KUGEL / EIN TREFFER, EIN ABSCHUSS / KUGEL ZURÜCK / DANEBEN? / LEBEN, KUGELN, ABSCHÜSSE / HURRY UP / DREI LEBEN / WER ZULETZT STEHT) and the German HUD from the same demos (`render.py --lang de`: "Leben n  Kugeln n  Abschüsse n", "... GEWINNT DIE RUNDE"; the mode name stays "One in the Chamber", as in the mod) | 2:01.4, 43.6 MB, 1920x1080 | `trailer_music.py cut --cut oitc --lang de` | music only |
| `oitc-gameplay-720p.mp4` | 720p copy of `oitc-gameplay.mp4` for phones and the player site (the site plays it on every screen) | 2:01.4, 23.8 MB, 1280x720 | two passes at 1400 kbit/s, the recipe of the Zombie video above | music only |
| `oitc-gameplay-de-720p.mp4` | 720p copy of `oitc-gameplay-de.mp4` | 2:01.4, 23.8 MB, 1280x720 | as above | music only |

Footage: mod v0.22.0 (server ZIP qagame + `vanguard_v000.022.000.pk3` from
the release, the same pk3 on server and client, no DEVELOPMENT BUILD tag),
recorded 2026-12-09 on the video rig with Omni-bots and VGTester
(spectator) only: `clip_oitcround.py` (`vg_mode oitc`, 3 lives, one
bullet, pistol + knife, kill refund on, 150 s rounds with the hurry-up at
75 s) on oasis (20 bots) and goldrush (24 bots). More bots than the mode
needs, for more fights in a short time (a 12-bot take had few kills).
The camera follows the closest bot with a loaded pistol and, for 6 s
after a kill, the killer, so streaks stay in the picture. The popup
"Bullet back! N in the chamber" goes to the killer only and is not in a
spectator demo; the caption says it, and the HUD line "Bullets" shows it.
Rendered in 1080p only in the demo windows the cut uses (a full 1080p
render of a 5-minute demo took ~90 min per language); the windows were
picked on 960x540 review renders of the whole demos. A third take on
radar was too dark at video scale and is not used.

Everything is the bots' own play, nothing staged. Not used: "ROUND
CANCELLED" at the start of each demo (the recipe restarts the round), the
frames where the camera switches to another bot (a frame with the wrong
weapon model or an empty view), a view into the sand. Game text that is
in the picture and was kept: the kill feed, "One in the Chamber: [BOT]...
is out of lives", the map's own "Allies capture the Old City!" lines,
"Picked up a Health Pack", bot names over the crosshair. Every frame
range used was checked, EN and DE: check sheets at two frames per second
of each video, the first and the last frame of every piece, every camera
switch inside a piece frame by frame (found by frame difference), full-size
frames at captions and banners: no
console, menus, cursor, chat caret, DEVELOPMENT BUILD tag, admin or rcon
centre prints, debug lines, demo-end or main-menu frames; only bots.
Captions sit in the middle of the picture (`'cappos': 'mid'`), so they
never cover the mode's HUD lines at the top centre.

**Music licence:** "Phonk" by lnplusmusic,
[Pixabay track page](https://pixabay.com/music/trap-phonk-phonk-phonks-music-278934/) (id 278934), used under the
[Pixabay Content License](https://pixabay.com/service/license-summary/) (use in videos allowed, no attribution
required; credited on the end card anyway). The repository's notice
(README) covers our own footage and text in these videos only, not the
music. The track itself is not in this repository.

**Deutsch:** Der Spielmodus One in the Chamber im Takt der Musik (EN/DE,
2:01.4, Mod v0.22.0, nur Bots): eine Kugel, ein Treffer tötet, nach dem
Abschuss ist die Kugel zurück, ohne Kugel bleibt das Messer; Hurry-up,
drei Leben und wer zuletzt steht. Die deutsche Fassung zeigt auch das
Spiel-HUD auf Deutsch. Alles ist echtes Bot-Spiel, nichts nachgeholfen.
Musik: "Phonk" von lnplusmusic
([Pixabay](https://pixabay.com/music/trap-phonk-phonk-phonks-music-278934/), Pixabay Content License); die
Lizenzhinweise des Repos gelten nur für unser eigenes Bildmaterial, nicht
für die Musik. `-720p` = kleinere Kopie fürs Handy. Abspielen im Browser:
<https://vanguardmod.github.io/vanguard-media/de/#oitc>.

## Trickjump gameplay video

| File | Shows | Length / size | Recipe | Music |
|---|---|---|---|---|
| `trickjump-gameplay.mp4` | The Trickjump mode cut to the beat (109.3 BPM; every cut on a bar): title card, the course as glowing outlines ("THE COURSE"), the clock that starts when the runner leaves the start zone ("THE CLOCK"), the speed meter ("SPEED METER"), checkpoint splits against the personal best and the server record ("SPLITS"), a finish with "NEW SERVER RECORD" ("NEW PERSONAL BEST", "SERVER RECORD"), practice with `/save` and `/load` ("PRACTICE") and `/tjreset` ("BACK TO THE START"), no damage and the endless sprint ("NOBODY GETS HURT", "ENDLESS SPRINT"), an admin placing the zones with `/vg_tj_zone` ("BUILD A COURSE"), the named missing checkpoints ("IN ORDER"), a montage of the record run in first and third person with the finish on the loudest bar, end card with vanguardmod.com and the music credit. With HUD (timer, UPS, splits are the subject); oasis, one player "Runner", no bots | 1:40.0 (the song's length), 35.8 MB, 1920x1080 | `trailer_music.py cut --cut tj` (cut list `CUT_TJ`); footage: client demos of scripted runs on a course placed in the Axis garrison streets, rendered frame-exact with the HUD (`render.py`). The cut list, its beat file and the take scripts are not in `tools/video/` yet | music only |
| `trickjump-gameplay-de.mp4` | the same with German cards and captions (DER PARCOURS / DIE UHR / TEMPO / ZWISCHENZEITEN / NEUE PERSÖNLICHE BESTZEIT / SERVERREKORD / ÜBEN / ZURÜCK ZUM START / NIEMAND WIRD VERLETZT / ENDLOS SPRINTEN / EIGENE PARCOURS / DER REIHE NACH) and the German HUD from the same demos ("NEUER SERVERREKORD", "Position gespeichert", "Lauf abgebrochen (/load)", "Checkpoints fehlen") | 1:40.0, 35.9 MB, 1920x1080 | `trailer_music.py cut --cut tj --lang de` | music only |
| `trickjump-gameplay-720p.mp4` | 720p copy of `trickjump-gameplay.mp4` for phones and the player site (the site plays it on every screen) | 1:40.0, 20.4 MB, 1280x720 | two passes at 1450 kbit/s + AAC 160 kbit/s, otherwise the recipe of the Zombie video above | music only |
| `trickjump-gameplay-de-720p.mp4` | 720p copy of `trickjump-gameplay-de.mp4` | 1:40.0, 20.4 MB, 1280x720 | as above | music only |

Footage: mod v0.24.1 (the public release: server qagame and pk3 from the
release, no DEVELOPMENT BUILD tag), recorded on the video rig, map oasis,
`vg_mode trickjump` with the default mode settings (knife only, endless
sprint). Every timed run ran under `map` (not `devmap`), so the mode stored
each time; the inputs are scripted (keys and one mouse turn), not a
human player. The player is called "Runner", the only name in the video.
The DE pieces start on the same game moments as the EN pieces (the DE
renders are offset by 0 to 1.1 s, measured per take with `align.py`).
Checks, EN and DE: every frame (frame difference; no stray frame; the
only hard jumps inside a piece are the white flash fades on the drops
and the `/load` and `/tjreset` teleports), a contact sheet of every piece
and a sheet of the text areas once per second: no console, menus,
cursor, chat caret, DEVELOPMENT BUILD tag or debug lines; only "Runner"
and the mode's own lines. Not shown: the intermission's record bar
(it is not in demo playback).

**Music:** "Weightless" by wahke, the project owner, who holds the rights;
credited on the end card ("Music: wahke – Weightless"). The song is in
this video only, not as a separate file.

**Deutsch:** Der Spielmodus Trickjump im Takt der Musik (EN/DE, 1:40.0,
Mod v0.24.1): Parcours mit Startzone, Checkpoints und Ziel, Uhr,
Tempoanzeige, Zwischenzeiten, Serverrekord, Üben mit /save, /load und
/tjreset, eigene Parcours mit /vg_tj_zone. Die deutsche Fassung zeigt auch
das Spiel-HUD auf Deutsch. Musik: "Weightless" von wahke (eigener Song des
Projektinhabers). `-720p` = kleinere Kopie fürs Handy. Abspielen im
Browser: <https://vanguardmod.github.io/vanguard-media/de/#trickjump>.

## Last Man Standing gameplay video

| File | Shows | Length / size | Recipe | Music |
|---|---|---|---|---|
| `lms-gameplay.mp4` | The Last Man Standing mode cut to the beat (131.8 BPM; every cut on a bar): title card, the countdown ("COUNTDOWN") and the rule line ("ONE LIFE": nobody respawns), free-for-all fights ("EVERY MAN FOR HIMSELF"), the round line counting the players left ("WHO IS LEFT"), a player out and spectating ("OUT"), the hurry-up that drains health ("HURRY UP"), the round banner "... IS THE LAST MAN STANDING" ("THE LAST MAN STANDING"), the team variant ("TEAM VARIANT") with a medic revive in time ("REVIVE IN TIME"), "2 lives per round" ("MORE LIVES"), the map result ("BEST OF THE MAP"), end card with vanguardmod.com and the music credit; the song fades out over the end card. With HUD (the mode's lines are the subject); oasis and goldrush, bots only | 2:19.8, 50.7 MB, 1920x1080 | `trailer_music.py cut --cut lms` (cut list `CUT_LMS`); footage: three bot takes (free-for-all, team variant, 2 lives) as spectator demos, rendered frame-exact with the HUD (`render.py`). The cut list, its beat file and the take scripts are not in `tools/video/` yet | music only |
| `lms-gameplay-de.mp4` | the same with German cards and captions (EIN LEBEN / JEDER GEGEN JEDEN / WER IST ÜBRIG / RAUS / HURRY UP / STEHT ALS LETZTER / TEAMVARIANTE / RECHTZEITIG WIEDERBELEBEN / MEHR LEBEN / BESTER DER MAP) and the German HUD from the same demos; every piece shows the same game moment as in the EN video | 2:19.8, 50.7 MB, 1920x1080 | `trailer_music.py cut --cut lms --lang de` | music only |
| `lms-gameplay-720p.mp4` | 720p copy of `lms-gameplay.mp4` for phones and the player site (the site plays it on every screen) | 2:19.8, 28.1 MB, 1280x720 | two passes at 1450 kbit/s + AAC 160 kbit/s, otherwise the recipe of the Zombie video above | music only |
| `lms-gameplay-de-720p.mp4` | 720p copy of `lms-gameplay-de.mp4` | 2:19.8, 28.1 MB, 1280x720 | as above | music only |

Footage: mod v0.24.1 (the public release, no DEVELOPMENT BUILD tag),
recorded on the video rig with Omni-bots and a spectator only:
free-for-all on oasis (16 bots, one life, an early hurry-up), the team
variant with medics, and a take with 2 lives per round. Every cvar of the
mode was set per take. Everything is the bots' own play, nothing staged.
The DE renders run 0.3 to 0.53 s apart from the EN renders (measured per
take with `align.py` at several moments); the cut corrects that, so every
DE piece starts on the same game moment as its EN piece. Checks, EN and
DE: every frame (frame difference; the unplanned jumps left are muzzle
flashes, explosions and the switch after a bot dies), a contact sheet of
every piece, a sheet of the text areas once per second: no console,
menus, cursor, chat caret, DEVELOPMENT BUILD tag, admin lines or debug
text; only bot names and the mode's own lines.

**Music:** "Last Heartbeat" by wahke, the project owner, who holds the
rights; credited on the end card ("Music: wahke – Last Heartbeat"). The
song is in this video only, not as a separate file.

**Deutsch:** Der Spielmodus Last Man Standing im Takt der Musik (EN/DE,
2:19.8, Mod v0.24.1, nur Bots): ein Leben, jeder gegen jeden, Hurry-up,
wer zuletzt steht, die Teamvariante mit Wiederbelebung und mehr Leben pro
Runde. Die deutsche Fassung zeigt auch das Spiel-HUD auf Deutsch. Musik:
"Last Heartbeat" von wahke (eigener Song des Projektinhabers). `-720p` =
kleinere Kopie fürs Handy. Abspielen im Browser:
<https://vanguardmod.github.io/vanguard-media/de/#lms>.

## 1v1 Duel gameplay video

| File | Shows | Length / size | Recipe | Music |
|---|---|---|---|---|
| `duel-gameplay.mp4` | The 1v1 Duel mode cut to the beat (140.0 BPM; every cut on a bar): title card, the countdown "<a> vs <b>" ("ONE ON ONE"), both duelists hunting each other ("FACE TO FACE"), "FIGHT in 1" ("FIGHT!"), the same loadout for both ("SAME WEAPONS"), a kill and the round banner "... WINS THE ROUND" ("LAST ONE STANDING"), a round that the round clock decides on health ("THE ROUND CLOCK"), the queue line "next: ..." under the round line ("THE QUEUE"), the 4 : 4 match point and the deciding kill with "... WINS THE DUEL", the winner against the next bot from the queue ("WINNER STAYS"), a montage ("BOTS DUEL TOO"), end card with vanguardmod.com and the music credit. With HUD (the round line and the queue line are the subject); goldrush and radar, bots only | 1:52.4 (the song's length), 40.0 MB, 1920x1080 | `trailer_music.py cut --cut duel` (cut list `CUT_DUEL`); footage: two bot takes (goldrush: 2 duels, 15 rounds; radar: 1 duel, 6 rounds) as spectator demos, rendered frame-exact with the HUD (`render.py`). The cut list, its beat file and the take scripts are not in `tools/video/` yet | music only |
| `duel-gameplay-de.mp4` | the same with German cards and captions (EINER GEGEN EINEN / AUGE IN AUGE / KAMPF! / GLEICHE WAFFEN / WER STEHEN BLEIBT / DIE RUNDENUHR / DIE WARTESCHLANGE / DER SIEGER BLEIBT / AUCH BOTS DUELLIEREN) and the German HUD from the same demos ("GEWINNT DIE RUNDE", "wer zuerst 5 hat"); every piece shows the same game moment as in the EN video | 1:52.4, 40.0 MB, 1920x1080 | `trailer_music.py cut --cut duel --lang de` | music only |
| `duel-gameplay-720p.mp4` | 720p copy of `duel-gameplay.mp4` for phones and the player site (the site plays it on every screen) | 1:52.4, 22.7 MB, 1280x720 | two passes at 1450 kbit/s + AAC 160 kbit/s, otherwise the recipe of the Zombie video above | music only |
| `duel-gameplay-de-720p.mp4` | 720p copy of `duel-gameplay-de.mp4` | 1:52.4, 22.7 MB, 1280x720 | as above | music only |

Footage: mod v0.24.1 (the public release, no DEVELOPMENT BUILD tag),
recorded on the video rig with Omni-bots and a spectator only:
`vg_mode duel`, first to 5 round wins, SMG loadout, the winner stays.
Two bots duel, the others wait in the queue; the spectator camera follows
one duelist per round, the other one in the next round, so both sides of
the fight are in the footage. Everything is the bots' own play, nothing
staged. The DE renders run 0.2 s (goldrush) and -0.03 s (radar) apart
from the EN renders (measured per take with `align.py`); the cut corrects
that, so every DE piece starts on the same game moment as its EN piece.
Checks, EN and DE: every frame (frame difference; the unplanned jumps
left are muzzle flashes and the switch after a duelist dies), a contact
sheet of every piece, a sheet of the text areas once per second: no
console, menus, cursor, chat caret, DEVELOPMENT BUILD tag, admin lines or
debug text; only bot names and the mode's own lines.

**Music:** "High Noon Arena" by wahke, the project owner, who holds the
rights; credited on the end card ("Music: wahke – High Noon Arena"). The
song is in this video only, not as a separate file.

**Deutsch:** Der Spielmodus 1v1 Duell im Takt der Musik (EN/DE, 1:52.4,
Mod v0.24.1, nur Bots): zwei Spieler kämpfen, alle anderen warten in der
Warteschlange; Countdown, gleiche Waffen, wer stehen bleibt, gewinnt die
Runde, wer zuerst 5 hat, gewinnt das Duell, und der Sieger bleibt für den
Nächsten. Die deutsche Fassung zeigt auch das Spiel-HUD auf Deutsch.
Musik: "High Noon Arena" von wahke (eigener Song des Projektinhabers).
`-720p` = kleinere Kopie fürs Handy. Abspielen im Browser:
<https://vanguardmod.github.io/vanguard-media/de/#duel>.

## Juggernaut gameplay video

New in v0.25.0: the mode is available from v0.25.0; the video is here
ahead of the release.

| File | Shows | Length / size | Recipe | Music |
|---|---|---|---|---|
| `juggernaut-gameplay.mp4` | The Juggernaut mode cut to the beat (140.0 BPM; every cut on a bar): title card, the first crown ("THE CROWN"), the flamethrower ("HEAVY WEAPON"), flames through a door ("BUILT LIKE A TANK": 250 health, takes 70 % damage, deals 150 %, runs faster), the crown changing hands ("THE KILLER INHERITS"), a hunter's view ("EVERYBODY HUNTS HIM"), the points ("SURVIVE TO SCORE"), the banner with the Juggernaut, his weapon, his score and the leader ("WHO WEARS IT"), the bounty ("BOUNTY"), a montage, the run to the win score ("FIRST TO 100"), bots ("BOTS HUNT TOO"), end card with vanguardmod.com and the music credit. With HUD (the banner is the subject); oasis and goldrush, bots only | 1:43.0 (the song's length), 36.1 MB, 1920x1080 | `trailer_music.py cut --cut jug` (cut list `CUT_JUG`); footage: two bot takes (oasis and goldrush, free-for-all) as spectator demos, rendered frame-exact with the HUD (`render.py`). The cut list, its beat file and the take scripts are not in `tools/video/` yet | music only |
| `juggernaut-gameplay-de.mp4` | the same with German cards and captions (DIE KRONE / SCHWERE WAFFE / GEBAUT WIE EIN PANZER / DER SIEGER ERBT / ALLE JAGEN IHN / ÜBERLEBEN ZÄHLT / WER SIE TRÄGT / KOPFGELD / WER ZUERST 100 HAT / AUCH BOTS JAGEN) and the German HUD from the same demos; every piece shows the same game moment as in the EN video | 1:43.0 (the song's length), 36.1 MB, 1920x1080 | `trailer_music.py cut --cut jug --lang de` | music only |
| `juggernaut-gameplay-720p.mp4` | 720p copy of `juggernaut-gameplay.mp4` for phones and the player site (the site plays it on every screen) | 1:43.0 (the song's length), 20.9 MB, 1280x720 | two passes at 1450 kbit/s + AAC 160 kbit/s, otherwise the recipe of the Zombie video above | music only |
| `juggernaut-gameplay-de-720p.mp4` | 720p copy of `juggernaut-gameplay-de.mp4` | 1:43.0 (the song's length), 20.9 MB, 1280x720 | as above | music only |

Footage: a v0.25.0 pre-release build of the mod, recorded on the video
rig with Omni-bots and a spectator only: `vg_mode juggernaut` with the
default settings (flamethrower, win score 100). Everything is the bots'
own play, nothing staged. Checks, EN and DE: every frame (frame difference), a contact sheet of
every piece, a sheet of the text areas once per second: no console,
menus, cursor, chat caret, build or version tag, admin lines or debug
text; only bot names and the mode's own lines.

**Music:** "Iron Colossus" by wahke, the project owner, who holds the
rights; credited on the end card ("Music: wahke – Iron Colossus"). The
song is in this video only, not as a separate file.

**Deutsch:** Der Spielmodus Juggernaut im Takt der Musik (EN/DE, 1:43.0,
neu in v0.25.0, nur Bots): ein Spieler trägt die Krone, ist zäher,
stärker und schneller und hat den Flammenwerfer; alle jagen ihn, wer ihn
tötet, übernimmt die Krone, und wer zuerst 100 Punkte hat, gewinnt die
Map. Die deutsche Fassung zeigt auch das Spiel-HUD auf Deutsch. Musik:
"Iron Colossus" von wahke (eigener Song des Projektinhabers). `-720p` =
kleinere Kopie fürs Handy. Abspielen im Browser:
<https://vanguardmod.github.io/vanguard-media/de/#juggernaut>.

## Blueprint gameplay video

New in v0.25.0: the mode is available from v0.25.0; the video is here
ahead of the release.

| File | Shows | Length / size | Recipe | Music |
|---|---|---|---|---|
| `blueprint-gameplay.mp4` | The Blueprint mode cut to the beat (133.0 BPM; every cut on a bar): title card, a structure close up ("BUILD, DON'T DESTROY"), both teams running out at the start ("READY AT THE BASE"), the Foundry zone and flag ("THE FOUNDRY"), a salvage carrier ("HAUL IT HOME"), pliers and the Frame appearing ("PLIERS OUT"), "next: Walls" at a build site ("FIVE STAGES"), dropped salvage ("DOWN MEANS DROP"), a medic's revive ("EVERY CLASS HAS A JOB"), the HUD with both structures, the Foundry and the clock ("ALWAYS IN VIEW"), a montage, the power-on countdown ("POWER-ON"), "THE ALLIES WIN THE RACE" ("THE RACE IS WON") and "THE AXIS WIN THE RACE" ("FOUR MAPS READY"), end card with vanguardmod.com and the music credit. No sabotage happened in the recorded races, so none is shown. With HUD; oasis and railgun, bots only | 1:25.0 (the song's length), 29.2 MB, 1920x1080 | `trailer_music.py cut --cut bp` (cut list `CUT_BP`); footage: four bot takes (two races each on oasis and railgun) as spectator demos, rendered frame-exact with the HUD (`render.py`). The cut list, its beat file and the take scripts are not in `tools/video/` yet | music only |
| `blueprint-gameplay-de.mp4` | the same with German cards and captions (BAUEN STATT ZERSTÖREN / BEREIT IN DER BASIS / DIE FOUNDRY / AB NACH HAUSE / ZANGE RAUS / FÜNF STUFEN / WER FÄLLT, VERLIERT IHN / JEDE KLASSE HAT EINEN JOB / IMMER IM BLICK / EINSCHALTEN / DAS RENNEN IST GEWONNEN / VIER MAPS BEREIT) and the German HUD from the same demos; every piece shows the same game moment as in the EN video | 1:25.0 (the song's length), 29.1 MB, 1920x1080 | `trailer_music.py cut --cut bp --lang de` | music only |
| `blueprint-gameplay-720p.mp4` | 720p copy of `blueprint-gameplay.mp4` for phones and the player site (the site plays it on every screen) | 1:25.0 (the song's length), 17.4 MB, 1280x720 | two passes at 1450 kbit/s + AAC 160 kbit/s, otherwise the recipe of the Zombie video above | music only |
| `blueprint-gameplay-de-720p.mp4` | 720p copy of `blueprint-gameplay-de.mp4` | 1:25.0 (the song's length), 17.4 MB, 1280x720 | as above | music only |

Footage: a v0.25.0 pre-release build of the mod, recorded on the video
rig with Omni-bots and a spectator only: `vg_mode blueprint` with the
shipped layouts of oasis and railgun. Everything is the bots' own play
(they take the Foundry, haul and build by themselves), nothing staged.
Checks, EN and DE: every frame (frame difference), a contact sheet of
every piece, a sheet of the text areas once per second: no console,
menus, cursor, chat caret, build or version tag, admin lines or debug
text; only bot names and the mode's own lines.

**Music:** "Forge the Front" by wahke, the project owner, who holds the
rights; credited on the end card ("Music: wahke – Forge the Front"). The
song is in this video only, not as a separate file.

**Deutsch:** Der Spielmodus Blueprint im Takt der Musik (EN/DE, 1:25.0,
neu in v0.25.0, nur Bots): bauen statt zerstören - zwei Teams bauen um
die Wette dasselbe Bauwerk, erobern die Foundry für Schrott, tragen ihn
heim, bauen fünf Stufen und überstehen den Einschalt-Countdown. Die
deutsche Fassung zeigt auch das Spiel-HUD auf Deutsch. Musik: "Forge the
Front" von wahke (eigener Song des Projektinhabers). `-720p` = kleinere
Kopie fürs Handy. Abspielen im Browser:
<https://vanguardmod.github.io/vanguard-media/de/#blueprint>.

## Freeze Tag gameplay video

New in v0.25.0: the mode is available from v0.25.0; the video is here
ahead of the release.

| File | Shows | Length / size | Recipe | Music |
|---|---|---|---|---|
| `freezetag-gameplay.mp4` | The Freeze Tag mode cut to the beat (100.0 BPM; every cut on a bar, some pieces slowed down): title card, the round countdown with the rule line ("TEAM ROUNDS"), first contact, a pistol duel and the victim frozen where he falls ("FROZEN, NOT DEAD"), a statue thawing ("THAW YOUR MATES"), a medic's syringe ("MEDIC SYRINGE"), two medics thawing together ("TEAM THAW"), frozen bodies after explosions and an air strike ("EXPLOSIVES TOO"), fights in the square, a round won when the last Axis is frozen, sudden death and the last Ally frozen ("ALL FROZEN"), the frozen view around the player's own body ("FROZEN VIEW"), end card with vanguardmod.com and the music credit; the song fades out over the end card. With HUD (the round line and the thaw bars are the subject); oasis, bots only | 1:55.9, 40.6 MB, 1920x1080 | `trailer_music.py cut --cut ft` (cut list `CUT_FT`); footage: one bot match (rounds 2 to 5) as a spectator demo, rendered frame-exact with the HUD (`render.py`), and one live take of the frozen view. The cut list, its beat file and the take scripts are not in `tools/video/` yet | music only |
| `freezetag-gameplay-de.mp4` | the same with German cards and captions (TEAMRUNDEN / EINGEFROREN, NICHT TOT / TAUT EURE KAMERADEN AUF / SANITÄTER-SPRITZE / GEMEINSAM AUFTAUEN / AUCH EXPLOSIONEN / ALLE EINGEFROREN / IM EIS) and the German HUD from the same demo; every piece shows the same game moment as in the EN video | 1:55.9, 40.5 MB, 1920x1080 | `trailer_music.py cut --cut ft --lang de` | music only |
| `freezetag-gameplay-720p.mp4` | 720p copy of `freezetag-gameplay.mp4` for phones and the player site (the site plays it on every screen) | 1:55.9, 23.5 MB, 1280x720 | two passes at 1450 kbit/s + AAC 160 kbit/s, otherwise the recipe of the Zombie video above | music only |
| `freezetag-gameplay-de-720p.mp4` | 720p copy of `freezetag-gameplay-de.mp4` | 1:55.9, 23.4 MB, 1280x720 | as above | music only |

Footage: a v0.25.0 pre-release build of the mod, recorded on the video
rig with Omni-bots and a spectator only, map oasis, `vg_mode freezetag`
with the default settings. Everything is the bots' own play, nothing
staged; the frozen view is a live take on the same map.
The DE renders run 0.3 s apart from the EN renders; the cut corrects
that. Checks, EN and DE: every frame (frame difference), a contact sheet of
every piece, a sheet of the text areas once per second: no console,
menus, cursor, chat caret, build or version tag, admin lines or debug
text; only bot names and the mode's own lines.

**Music:** "Thaw the Line" by wahke, the project owner, who holds the
rights; credited on the end card ("Music: wahke – Thaw the Line"). The
song is in this video only, not as a separate file.

**Deutsch:** Der Spielmodus Freeze Tag im Takt der Musik (EN/DE, 1:55.9,
neu in v0.25.0, nur Bots): Teamrunden, wer fällt, friert ein, nur das
eigene Team taut ihn wieder auf, Sanitäter-Spritze, Sudden Death und die
Kamera um den eigenen eingefrorenen Körper. Die deutsche Fassung zeigt
auch das Spiel-HUD auf Deutsch. Musik: "Thaw the Line" von wahke (eigener
Song des Projektinhabers). `-720p` = kleinere Kopie fürs Handy. Abspielen
im Browser: <https://vanguardmod.github.io/vanguard-media/de/#freezetag>.

Not shown: the INTERNET tab of the browser (third-party servers). The
browser shows the ET: Legacy master's MOTD line ("*** 2.86.2
Released! ***") at the top; it is engine text, not ours.
