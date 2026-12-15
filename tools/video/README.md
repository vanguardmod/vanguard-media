# Video pipeline (feature clips)

Scripts that make the short feature clips in [`videos/`](../../videos/)
(10–30 s, 1920x1080 from demos / 1280x720 live, 30 fps, game sound
only). They are tools, not part
of the mod; MIT like the other scripts in `tools/` (header in each file).

**Deutsch (Kurzfassung):** Ein Clip entsteht in drei Schritten: (1) auf
einem eigenen Test-Rig (Xvfb + Server mit Omni-Bots + Client
„VGTester“) ein ET-Demo aufnehmen, gesteuert von einem Rezept-Skript
`clip_*.py`; (2) das Demo mit der Video-Aufnahme der Engine bildgenau
als AVI mit Ton rendern (`render.py`, EN und DE aus demselben Demo);
(3) mit ffmpeg zu einer kleinen MP4 (H.264, +faststart) plus Poster-PNG
kodieren (`encode.py`). Szenen, die ein Demo nicht zeigen kann (Menüs,
die Versteck-Kamera), nimmt `live.py` direkt im laufenden Spiel auf
(720p; der Server läuft dabei in Zeitlupe, weil der Software-Renderer
live nur ~12–19 fps schafft). Dazu kommen `clip_chat.py` (der neue
Chat mit Bots, die auf Kommando schreiben) und `trailer.py` (Trailer aus
den fertigen Clips plus Text-Karten, nur Spielsound, keine Musik).
`trailer_music.py` schneidet einen Trailer auf einen Musiktitel: Takt- und
Abschnittsanalyse, Schnitte immer auf dem Beat; Zusatzmaterial aus
`clip_battle.py` (Bot-Runde Gun Game, als Zuschauer verfolgt). Mit eigener
Schnittliste macht dasselbe Skript die Gameplay-Videos zu Hide 'n Seek
(`--cut hns`, Material aus `clip_hnsround.py`/`clip_hnslive.py`),
Zombie (`--cut zombie`, Bot-Runden aus `clip_zombieround.py`), Gun
Game (`--cut gungame`, Bot-Runden aus `clip_gungameround.py`) und One in
the Chamber (`--cut oitc`, Bot-Runden aus `clip_oitcround.py`; in 1080p
nur die Ausschnitte der Demo gerendert, die der Schnitt braucht:
`render.py --seek --length`).
Vor dem Veröffentlichen wird jedes Bild pro Sekunde geprüft (Prüfbogen
`--sheet`).

## How a clip is made

```
clip_<feature>.py  ->  demos/<name>.dm_84        (record on the rig)
render.py          ->  videos/<name>.avi[_...]   (engine renders the demo)
encode.py          ->  <clip>.mp4 + <clip>.png   (ffmpeg, then AVI deleted)
```

1. **Record a demo.** `clip_gungame.py`, `clip_tripmine.py`, ... start
   their own rig through `etrig.py` (virtual display, dedicated server
   with Omni-bots, the client `VGTester`) and play the scene by script:
   rcon, client commands through a key bind (`F9` → `exec vgrig.cfg`),
   key presses and fire-button presses with `xdotool`. **No menu is ever
   clicked** and nothing is typed into the console. The client records
   an ordinary ET demo (`record` / `stoprecord`).
2. **Render the demo.** `render.py <demo>` starts a fresh client that
   plays the demo with ET: Legacy's `video` command. The engine then
   advances the game by exactly 1/30 s per picture, however long the
   software renderer takes, and writes the mixer's sound for that same
   1/30 s: frame-exact, in sync, no dropped frames, even on a box that
   manages 5 fps live. Output: uncompressed AVI (BGR + 16-bit PCM),
   split by the engine into `<name>.avi`, `<name>.avi_`, ... at 2 GB
   (about 11 s of 1080p). The render client uses a clean HUD (below).
   Because cgame translates the texts at playback time, the **same
   demo** renders in English (`--lang en`) and German (`--lang de`).
3. **Encode.** `encode.py` (or `render.py --encode`) joins the parts and
   writes an MP4: H.264 High, yuv420p, CRF 23 capped at 1800 kbit/s,
   `+faststart`, AAC 128 kbit/s loudness-normalised to -16 LUFS, 0.25 s
   fades at the cut points; a poster PNG from the finished MP4; with
   `--webm` also VP9/Opus; with `--sheet` a check sheet (one frame per
   second). The AVI parts are deleted afterwards.
4. **Check every second** of the clip on the sheet (and single frames
   at full size where text matters): no console, no chat or notify
   lines, no mouse cursor, no debug text, no centre print that is not
   the subject, only bot names and `VGTester`, no IP address.

Live capture (`live.py`) is for what a demo cannot show: the menus
(there is no demo of the UI) and the Hide 'n Seek hider cam (cgame
draws it only for the live player, never in demo playback, see
`CG_VG_HideCam_Active`). It uses the engine's `cl_avidemo` with
`cl_forceavidemo 1`: the same fixed 1/30 s step and the same AVI with
sound, but the game keeps talking to the server. What that means in
practice:

- The software renderer manages only ~12–19 fps live at 1280x720
  (the live clips are 720p; ~19 fps in game with mod v0.19.0, measured
  for the hider cam). The client clock advances 1/30 s per rendered
  frame, so it falls behind the server and gets re-synced: the clip
  jumps. Fix: the server runs in **slow motion** during the take
  (sv_cheats `timescale`, ideally fps/30: 0.6 for the hider cam and the
  in-game menus, 0.4 for the chat clip; `VGV_LIVE_TIMESCALE`).
  Too slow a timescale makes the clip itself slow motion, too fast a
  one makes it jump. Waits in the recipe are given in game seconds and divided by
  the timescale. The sound is captured per frame and plays at normal
  speed in the clip.
- Menu letter keys differ per language; German menus have them since
  mod v0.19.0 (`clip_menus.py` KEYS).
  One gap in v0.19.0: the German in-game ABSTIMMEN loses its letter A
  to the hidden ADMIN button, so the German clip skips the vote page.
- The menus render at ~21 fps with mod v0.19.0 (~11 fps with v0.17);
  their waits are in clip seconds and divided by `VGV_MENU_RATE`
  (default 0.7 clip seconds per real second; 0.37 for v0.17 builds).
- The menu cursor starts top-left over the logo; `clip_menus.py` moves
  it off screen to the bottom-right (relative motion, no click). A frame
  or two can still show it right after a menu opens; `encode.py --drop
  FROM TO` cuts such frames out (picture and sound).
- Connecting to a server ends the capture (the engine writes the part);
  `clip_menus.py` starts it again in game, so the clip cuts from the
  main menu straight into the game, without the loading screen.
- `stopvideo` goes through the in-game F9 bind, which does not fire
  while a menu is open: close every menu before `live.stop()`, or the
  capture keeps writing (about 2.7 MB per frame at 720p).
- The file name is chosen by the engine: `videos/_0000.avi`,
  `_0001.avi`, ...

## Clean frames

`etrig.py` writes these into the client's `autoexec.cfg` and profile:

- a custom HUD `vgvideo` (`profiles/VGTester/hud.dat`, `cg_altHud
  vgvideo`): the stock ETmain HUD without the REPLAY marker, spectator /
  limbo / follow hints, chat, vote text, FPS, ping, lagometer, clock and
  the missile camera. Kill feed and centre prints stay - they are
  usually the subject.
- `con_notifytime 0`, `cg_teamChatTime 0`, `cg_voiceChats 0`,
  `cg_drawEnvAwareness 0`, `cg_drawTeamOverlay 0`, `demo_infoWindow 0`,
  `demo_drawTimeScale 0` (the demo player's own help window).

## Setup

Requirements: an ET: Legacy engine build (`etl.x86_64`,
`etlded.x86_64`), a VanguardMod build (`build/vanguard` with the mod pk3,
configured with `-DCROSS_COMPILE32=OFF -DBUILD_MOD_PK3=ON`), the stock
`pak0-2.pk3`, an Omni-bot runtime, an `Xvfb` with GLX, `xdotool`, and
Python 3.9+ with `imageio-ffmpeg` (static ffmpeg binary) and `Pillow`
(check sheets only), e.g. in a throw-away venv:

```
python3 -m venv /tmp/videnv
/tmp/videnv/bin/pip install imageio-ffmpeg pillow
```

These are tools for making media, **not** dependencies of the mod.

Everything is configured through environment variables (defaults in
`etrig.py`): `VGV_ENGINE`, `VGV_MOD`, `VGV_ETMAIN`, `VGV_OMNIBOT`,
`VGV_XVFB`, `VGV_WORK` (rig folder: logs, pidfiles, base paths),
`VGV_DISPLAY` (`:18`), `VGV_PORT` (server, `27977`), `VGV_CLIPORT`
(client, `27974`), `VGV_RCON`, `VGV_WIDTH`/`VGV_HEIGHT` (`1920x1080`),
`VGV_SRVHOME`, `VGV_CLIHOME`, `FFMPEG` (optional ffmpeg path).

Disk: a 1080p render needs ~6 MB per frame (~5.6 GB for 30 s) until it
is encoded; keep `VGV_CLIHOME` on a disk with room, not on a small tmpfs.

## Example

```
export VGV_XVFB=/path/to/Xvfb
PY=/tmp/videnv/bin/python3
$PY clip_gungame.py --name gg1                       # rig up, record
$PY etrig.py down client
$PY render.py gg1 --out gg1-en --lang en --encode out/gungame --sheet out/gungame-check.png
$PY render.py gg1 --out gg1-de --lang de --encode out/gungame-de
$PY etrig.py down                                    # stop everything

# live clips print their AVI part(s); encode them yourself
$PY clip_hns.py --lang en > parts.txt
$PY encode.py $(cat parts.txt) out/hns --sheet out/hns-check.png
```

## Rig safety

- Processes are stopped only through the pidfiles the scripts wrote
  (`etrig.py down`), never by name: other people's servers on the same
  machine run binaries with the same names.
- Commands reach the client through a cfg and the F9 bind, never by
  typing into the console (letters typed into a menu are hotkeys).
- The mouse is only used in game (fire button, relative motion); menus
  are opened with their underlined letter keys and `vg_menupage`.

## Files

| File | What |
|---|---|
| `etrig.py` | The rig: Xvfb, server, client, rcon, client commands, clean-frame settings |
| `render.py` | Demo → AVI with the engine's `video` command (optionally straight to `encode.py`) |
| `encode.py` | AVI parts → MP4 (+ WebM), poster PNG, check sheet |
| `live.py` | Live capture with `cl_avidemo` (menus, hider cam, chat) |
| `clip_*.py` | One recipe per clip; the docstring says what the clip shows and why it is scripted that way |
| `trailer.py` | The trailer: text cards (logo + DIN font, drawn with Pillow) and pieces of the finished clips, normalised, joined and encoded like a clip; EN and DE differ only in the cards and the clip language |
| `trailer_music.py` | The music trailer: `analyse` finds the track's beat grid and sections (numpy + scipy, tool-only), `cut` builds the video from a cut list in bars so every cut lands on a beat; captions and cards per language |
| `clip_hnsround.py` | Raw footage for the Hide 'n Seek video: bot-only Hide 'n Seek rounds as a demo; VGTester spectates, follows a hider while they hide and the seeker closest to a hider while they seek |
| `clip_hnslive.py` | Raw footage for the Hide 'n Seek video, live: VGTester hides (hider cam, visibility meter, a seeker put by his window with `--lure`, the round banner) or, with `--seeker`, seeks (the blindfold, the release, the sprint) |
| `trailer_music_beats_hns.json` | `analyse` of the Hide 'n Seek video's track (numbers only) |
| `clip_zombieround.py` | Raw footage for the Zombie video: bot-only Zombie rounds (`vg_mode zombie`, several patient zeros) as a demo; VGTester spectates, follows humans in the countdown, the zombie closest to a human in the round (with short human stints for the shooting) and the hunter of the last human |
| `trailer_music_beats_zombie.json` | `analyse` of the Zombie video's track (numbers only) |
| `clip_gungameround.py` | Raw footage for the Gun Game video: bot-only Gun Game rounds (`vg_mode gungame`, 10-step ladder, multikill announcements) as a demo; VGTester spectates and follows the leader, short stints on other bots, the bot on the knife step (with the knife assist) |
| `trailer_music_beats_gungame.json` | `analyse` of the Gun Game video's track (numbers only) |
| `clip_oitcround.py` | Raw footage for the One in the Chamber video: bot-only One in the Chamber rounds (`vg_mode oitc`, 3 lives, one bullet, pistol + knife) as a demo; VGTester spectates and follows the closest bot with a loaded pistol, a killer for a few seconds after his kill (streaks) |
| `trailer_music_beats_oitc.json` | `analyse` of the One in the Chamber video's track (numbers only) |
| `clip_battle.py` | Raw footage for the music trailer: a bot-only Gun Game round (12 Omni-bots, explosive ladder), VGTester spectates and follows one bot after another; `--map` for other stock maps |
| `youtube_art.py` | The YouTube package images in `youtube/`: one thumbnail per English video (`youtube/<name>/<name>-thumbnail.png`) (a checked still, the logo, Liberation Sans Bold, OFL), the channel banner (2560x1440, content in the 1546x423 safe area) and the avatar (800x800); `--vanguard <checkout> --media <this repo>`, see [`youtube/README.md`](../../youtube/README.md) |

## Trailer

`trailer.py` cuts the trailer from the finished clips in `videos/`:
a title card with the logo, a short section card before each feature
("GUN GAME - one kill, next weapon"), a piece of the clip, and an end
card with `vanguardmod.com`. The cut is a list in the script (`cut()`),
so a re-recorded clip only needs a new run. Game sound only - no music
(owner's rule). The card texts say only what the clips show.

```
$PY trailer.py --lang en --clips ../../videos \
    --logo <vanguard>/assets-source/branding/logo_master.png \
    --font <vanguard>/misc/din1451alt.ttf out/trailer.mp4
```

## Music trailer

`trailer_music.py` cuts a trailer to a music track (owner's request; the
plain `trailer.py` keeps game sound only).

1. `trailer_music.py analyse TRACK beats.json` - decodes the track,
   builds an onset envelope (spectral flux), finds the tempo
   (autocorrelation) and the beat phase (the grid that hits the most
   onsets), the downbeat (the most bass), the energy per bar, and splits
   the track into sections where the bar energy jumps. Prints BPM and
   the sections, writes everything to the JSON. numpy and scipy are
   needed for this step only (a venv; no repository depends on them).
   The analysis of the current track is kept as `trailer_music_beats.json`
   (numbers only; the track itself is not in the repository).
2. Read the sections, then write the cut list `CUT_EN` in the script:
   positions in bars, so the cuts land on beats; big moments (a blast,
   the round banner, the chat window) on downbeats of the drops, calm
   shots (title, menus, the hider cam) in the intro and breakdowns.
   Where a moment sits inside a clip (the blast at 11.95 s ...) is noted
   next to its line.
3. `trailer_music.py cut --beats beats.json --track TRACK --clips DIR
   [--clips DIR ...] --logo ... --font ... [--lang de] [--sfx] out.mp4`
   - the video lasts exactly as long as the track. `--sfx` mixes short
   game-sound accents under the music (level per piece in the cut);
   without it the sound is the music alone.

Extra footage: `clip_battle.py` (a bot Gun Game round, spectated), then
`render.py <demo> --set cg_drawSpectatorNames 0 [--set cg_draw2D 0]`.
The track is never committed (licence and size); its credit is on the
end card.

### Several cuts, one script

Each cut list belongs to one track and has its own texts:
`--cut trap` (default) is the music trailer above (`CUT_EN`, `TEXT`),
`--cut hns` the Hide 'n Seek gameplay video (`CUT_HNS`, `TEXT_HNS`;
Elijah K - "The Moment of Truth", long version, 92.69 s, analysis in
`trailer_music_beats_hns.json`), `--cut zombie` the Zombie gameplay
video (`CUT_ZOMBIE`, `TEXT_ZOMBIE`, see below), `--cut gungame` the Gun
Game gameplay video (`CUT_GUNGAME`, `TEXT_GUNGAME`, see below), `--cut oitc`
the One in the Chamber gameplay video (`CUT_OITC`, `TEXT_OITC`, see below). `cut` refuses a `--beats` file of a
track with another length (`CUT_TRACK_LEN`), as a wrong grid would put
every cut off the beat without any other error.

Footage for `--cut hns` (the names the cut list looks up in `--clips`):

```sh
clip_hnsround.py --map oasis --name vg-hns-oasis --seekers 3 --hide 20 --seek 60 --infect 1
render.py vg-hns-oasis --stream --set cg_drawSpectatorNames 0 --encode DIR/hns-oasis
clip_hnsround.py --map adlernest_hns --name vg-hns-adler --seekers 3 --hide 20 --seek 45 --infect 0 --rounds 2
render.py vg-hns-adler --stream --set cg_drawSpectatorNames 0 --encode DIR/hns-adler
render.py vg-hns-adler --out vg-hns-adler-clean --stream --set cg_drawSpectatorNames 0 \
          --set cg_draw2D 0 --encode DIR/hns-adler-clean
clip_hnslive.py --map oasis --seek 40 --bots 4 --lure 7506 4671 -440 160   # -> hns-live2.mp4
clip_hnslive.py --seeker --map adlernest_hns --hide 20 --seek 60            # -> hns-seeker.mp4
```

The live takes print their AVI parts; encode them with `encode.py`
(no fade, no loudnorm: raw footage). adlernest_hns is not a stock map:
its pk3 goes into `<rig>/srvbase/etmain` and `<rig>/clibase/etmain`,
its waypoints (`assets/omni-bot/nav/adlernest_hns*` of the mod) into
the Omni-bot `et/nav`. Bots do not hide on purpose (Omni-bot runs its
map goals), so the bot hiders flee rather than hide - fine on video.
The hider cam and the blindfold exist only in live captures (cgame
draws neither in demo playback).

Footage for `--cut zombie` (Alex Morgan - "Gaming Stream (Arcade
Session)", Pixabay, 127.08 s, 130.4 BPM, analysis in
`trailer_music_beats_zombie.json`; mod v0.20.0 from the release ZIPs):

```sh
clip_zombieround.py --map oasis    --name vg-zombie-oasis    --first 4 --damage 80 --roundtime 75 --rounds 3
clip_zombieround.py --map goldrush --name vg-zombie-goldrush --first 4 --damage 80 --roundtime 75 --rounds 3
clip_zombieround.py --map radar    --name vg-zombie-radar    --first 4 --damage 80 --roundtime 75 --rounds 3
render.py vg-zombie-oasis --stream --set cg_drawSpectatorNames 0   # likewise goldrush, radar
# join the MKV parts render.py prints, without re-encoding:
ffmpeg -f concat -safe 0 -i parts.txt -c copy DIR/zombie-oasis.mkv
```

The footage stays near-lossless MKV (no `--encode`): `trailer_music.py
cut` reads it like an MP4 and encodes only once, at the end. Bot zombies
are weak (a knife and Omni-bot's normal goals): with one patient zero and
the stock 35 knife damage a 45 s round on oasis had no knife infection
at all. Four patient zeros and `--damage 80` give chases, infections,
a last human and both round outcomes within three rounds of 75 s.
`clip_zombieround.py` hands its cvars to the server as one cfg
(`+exec vgzombie.cfg`): the engine keeps at most 32 `+` commands from
the command line, and with etrig's own a `+set` per cvar pushed the
`+devmap` out (the server idled without a map).

Footage for `--cut gungame` (ikoliks_aj - "Gaming Music", Pixabay
614619, 140.43 s, 100.0 BPM, analysis in `trailer_music_beats_gungame.json`;
mod v0.20.1 from the release ZIPs; the server ZIP has no 64-bit
`omnibot_et.x86_64.so`, the rig's Omni-bot copy takes it from the mod's
`vendor/omnibot-runtime`):

```sh
clip_gungameround.py --map oasis    --name vg-gg-oasis    --rounds 1
clip_gungameround.py --map goldrush --name vg-gg-goldrush --rounds 1 --bots 16
clip_gungameround.py --map fueldump --name vg-gg-fueldump --rounds 1
render.py vg-gg-oasis --out gg-oasis --stream --set cg_drawSpectatorNames 0   # likewise goldrush, fueldump
ffmpeg -f concat -safe 0 -i parts.txt -c copy DIR/gg-oasis.mkv
```

The recipe follows the leader (the HUD line then counts his steps up)
with short stints on other bots, and the bot on the knife step for good.
Omni-bots with only a knife hardly ever land a stab: in the first take
four bots sat on the knife step for 200 s without a knife kill, so after
`--knife-assist` seconds (25) the recipe puts the nearest enemy in front
of him and, if he does not stab within 1.5 s, deals the kill as his knife
kill (`vg_funtest hurt <victim> <bot> 1000 5`) - the video cuts after
the teleport, and `videos/INDEX.md` says so. On fueldump (big map) the
bots spread out and the race was slow; only its first 160 s were rendered.
Each demo renders at ~7 frames/s on the rig box (a 193 s demo took 25 min).

Footage for `--cut oitc` (lnplusmusic - "Phonk", Pixabay 278934,
121.44 s, 113.3 BPM, analysis in `trailer_music_beats_oitc.json`; mod
v0.22.0 from the release ZIPs, the same pk3 on server and client):

```sh
clip_oitcround.py --map oasis    --name vg-oitc-oasis2    --bots 20 --rounds 2 --max 480
clip_oitcround.py --map goldrush --name vg-oitc-goldrush2 --bots 24 --rounds 2 --max 480
# review: the whole demo, small (seek 0 = demo times in the file)
VGV_WIDTH=960 VGV_HEIGHT=540 render.py vg-oitc-oasis2 --out rv-oitc-oasis2 --seek 0 --stream \
          --set cg_drawSpectatorNames 0
# then 1080p only in the windows the cut uses (OITC_WIN in trailer_music.py), EN and DE:
render.py vg-oitc-oasis2 --out oitc-oasis-b    --seek 30 --length 42 --stream --set cg_drawSpectatorNames 0
render.py vg-oitc-oasis2 --out oitc-oasis-b-de --seek 30 --length 42 --stream --set cg_drawSpectatorNames 0 --lang de
ffmpeg -f concat -safe 0 -i parts.txt -c copy DIR/oitc-oasis-b.mkv     # likewise every window
```

More bots than the mode needs: with 12 bots on oasis a round had few
kills and long walks; 20-24 bots give fights all the time. The recipe's
camera follows the bot closest to an enemy, preferring one with a loaded
pistol (`--loaded`), and a killer for `--streak` seconds after his kill,
so streaks stay in the picture; `--hold` / `--margin` keep it from
jumping between bots. The "Bullet back!" popup goes to the killer only
and is not in a spectator demo. Radar was too dark for video. A whole
5-minute demo in 1080p took ~90 min per language on the shared box
(~0.12x real time), so the windows were picked on 960x540 review renders
and only they were rendered in 1080p: `render.py --seek S --length L`
(`seek` counts from the demo's first snapshot; the engine runs the
command buffer twice per frame, so `--length` waits 2 x L x fps).
Two catches, both handled in the cut list: the 960x540 review renders
ran slightly long (up to 3.7 s by the end of a 5-minute demo), so every
time picked on them was matched to the 1080p window by frame comparison;
and `seek` lands on a snapshot, so a DE window can start up to a second
later in the demo than its EN twin (`OITC_DE_SHIFT`, measured the same way).

`render.py --stream` compresses every 2 GB AVI part to a near-lossless
MKV as soon as the engine closes it and deletes the raw part: a
4-minute demo is ~43 GB raw at 1080p, with `--stream` at most two raw
parts (~4 GB) exist at a time.

## Chat clip and bots that talk

`clip_chat.py` needs bots that type on cue. Omni-bot has no such
command, so the rig's own omni-bot copy gets one: `clip_chat.py`
appends its `VGSAY_GM` block to that copy's
`global_scripts/commands.gm` (once, before the server starts); then `/bot vgsay <name> say_team <text>`
makes the bot run the chat command like a player. This is a change to
the rig's copy only, never to the mod or a server.
