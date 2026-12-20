# VanguardMod media

Screenshots and other media of [VanguardMod](https://github.com/vanguardmod/vanguard-mod)
for the manual ([vanguardmod/vanguard-manual](https://github.com/vanguardmod/vanguard-manual)), the
website, the project READMEs (shown from here, never copied) and
announcements. This repo is the single source of truth for images;
the manual copies the files it needs into its own `images/` folder at build time
so the book stays buildable from one repo.

## Layout

| Folder | Contents |
|---|---|
| `hitboxes/` | Hitbox visualisation (stand / crouch / prone, head / body / legs), bullet traces |
| `fun-modes/` | Fun-mode features (throwing knives, double jump, weapon wars, …) and game modes (Hide 'n Seek, Gun Game, Zombie, Trickjump, Last Man Standing, 1v1 Duel, One in the Chamber, Juggernaut, Freeze Tag, Blueprint, Lua modes) |
| `cup/` | Competitive (cup) features: knife round and map veto (v0.24.0), English and German |
| `menus/` | In-game menus (main menu, changelog, admin menu, …) |
| `chat/` | The configurable in-game chat (v0.19.0): looks A / B / C / classic and the typing view, English and German |
| `progress/` | XP save, prestige and skill rating: the scoreboard's Skill Rating and Prestige views, English and German |
| `console/` | Console output (banner, `vg_status`, …) |
| `banners/` | Rotating server banners (v0.16.0) in every position (top, popup, centre, chat, console), English and German |
| `config-builder/` | Config Builder GUI, English and German |
| `website/` | vanguardmod.com: public pages, account pages, error pages and the three admin panels; desktop (1280 px), full-page and phone (390 px) shots, EN + DE |
| `videos/` | Short feature clips (15–40 s MP4 with sound, poster PNG next to each): Gun Game, trip mine, Hide 'n Seek hider cam, menus, chat, plus the trailer, the music trailer, the game modes trailer and the Hide 'n Seek, Zombie, Gun Game and One in the Chamber gameplay videos; own `INDEX.md`, see "Videos" below |
| `site/` | The video player pages published on GitHub Pages, <https://vanguardmod.github.io/vanguard-media/> (EN) and [`/de/`](https://vanguardmod.github.io/vanguard-media/de/) (DE): music trailer, the game modes trailer "Frontline Rising" and the Hide 'n Seek, Zombie, Gun Game, One in the Chamber, Trickjump, Last Man Standing, 1v1 Duel, Juggernaut, Blueprint and Freeze Tag gameplay videos (the last three are new in v0.25.0; the site plays their 720p copies; the 1080p files are download links into this repository), and the feature clips. Only the two HTML files live here; the workflow `.github/workflows/pages.yml` copies in at build time only the files of `videos/` that the pages reference (a Pages site may be at most 1 GB). No external requests, cookies or trackers |
| `gifs/` | Short animated GIFs of all topics (Config Builder, website, …); topic = file-name prefix, own `INDEX.md` |
| `youtube/` | YouTube upload package (English only): one folder per video, `youtube/<name>/` with the English 1080p video `<name>.mp4` (the same file as `videos/<name>.mp4`), the thumbnail `<name>-thumbnail.png` (1280x720) and the upload text `<name>.md` (paste-ready title, description with chapters, tags); channel banner and avatar, channel texts and the owner's upload checklist; own [`README.md`](youtube/README.md). Images made by `tools/video/youtube_art.py` |
| `social/` | Vertical clips (9:16, 1080x1920, 20-30 s, music only) of the game modes for TikTok, Instagram Reels and YouTube Shorts: one folder per clip, `social/<clip>/`, with the video, a cover image, a poster and `<clip>.md` (paste-ready post texts for the three platforms and the posting settings); music by wahke (the project owner's own songs, rights with him); not on the Pages site; own [`README.md`](social/README.md) with the clip list and a posting order |
| `forum/` | Images for forum posts (BBCode `[img]`, linked from GitHub): the logo (512 px, transparent), the banner (1200x630) and one picture per server of play.vanguardmod.com (720x406, JPEG); own [`README.md`](forum/README.md) |
| `tools/` | Asset guide for model, texture and sound makers, plus our check scripts `md3check.py`, `tgacheck.py`, `wavcheck.py` (MIT); see below. `tools/video/`: the video pipeline that makes the clips in `videos/` (MIT) |

## Conventions

- File names: `<topic>-<detail>[-de].png`, lowercase, hyphens
  (e.g. `hitboxes-prone-side.png`, `config-builder-identity-de.png`).
  `-de` marks a German-UI variant; images without text have no suffix.
- GIFs: `gifs/<topic>-<detail>[-de].gif`, 3–8 s, max 800 px wide,
  < 1.5 MB, ≤128 colours, demo data only; each GIF has a still frame
  `<name>-still.png` next to it (used by the manual's PDF and as the
  poster image on the website).
- Videos: `videos/<topic>-<detail>[-de].mp4`, 15–40 s (trailer up to 120 s), H.264 + AAC,
  `+faststart`, ideally < 8 MB, game sound only; poster `<name>.png`
  (1280x720) next to it; made with [`tools/video/`](tools/video/README.md).
- PNG, 1280x720 for in-game shots unless a crop is clearer. Release
  batches may use 1920x1080 (the v0.18.0 menu and game-mode set does);
  `INDEX.md` notes the size per batch.
- Every image has a line in the folder's `INDEX.md`: file, what it shows,
  mod version, map, relevant cvars, date — so a shot can be reproduced
  when the mod changes.
- No player names other than test bots / `VGTester`, no IP addresses,
  no GUIDs in any image.
  Exception for website shots: they are taken on a local copy of the site
  with an invented demo data set (made-up player/clan names,
  `@example.com` accounts, documentation IPs 203.0.113.x / 198.51.100.x,
  fake ban ids and GUID hashes) — never real accounts or real data; see
  `website/INDEX.md`.

## Videos

Short feature clips and a trailer with game sound (mod v0.19.0, oasis,
bots). Details and recipes: [`videos/INDEX.md`](videos/INDEX.md).

**Watch in the browser (also on phones):** <https://vanguardmod.github.io/vanguard-media/>
(English) · <https://vanguardmod.github.io/vanguard-media/de/> (Deutsch). GitHub's own
file page does not play an MP4 on a phone, so the project READMEs link this
player instead (GitHub Pages, built from `site/`). The player plays the
720p copies (`*-720p.mp4`); "Download 1080p" under each player fetches the
1080p file from this repository. (A Pages site may be at most 1 GB, and
all 1080p files together are larger, so the site carries only the 720p
copies, the short clips and the posters.)

| Clip | EN | DE |
|---|---|---|
| Music trailer (cut to the beat; music: Anton Vlasov – Trap Epic, Pixabay) | [trailer-music.mp4](videos/trailer-music.mp4) (2:04.8) | [trailer-music-de.mp4](videos/trailer-music-de.mp4) (2:04.8) |
| Hide 'n Seek gameplay (cut to the beat; music: Elijah K – The Moment of Truth, Pixabay) | [hns-gameplay.mp4](videos/hns-gameplay.mp4) (1:32.7) | [hns-gameplay-de.mp4](videos/hns-gameplay-de.mp4) (1:32.7) |
| Zombie gameplay (cut to the beat; music: Alex Morgan – Gaming Stream (Arcade Session), Pixabay) | [zombie-gameplay.mp4](videos/zombie-gameplay.mp4) (2:07.1) | [zombie-gameplay-de.mp4](videos/zombie-gameplay-de.mp4) (2:07.1) |
| Gun Game gameplay (cut to the beat; music: ikoliks_aj – Gaming Music, Pixabay) | [gungame-gameplay.mp4](videos/gungame-gameplay.mp4) (2:20.4) | [gungame-gameplay-de.mp4](videos/gungame-gameplay-de.mp4) (2:20.4) |
| One in the Chamber gameplay (cut to the beat; music: lnplusmusic – Phonk, Pixabay) | [oitc-gameplay.mp4](videos/oitc-gameplay.mp4) (2:01.4) | [oitc-gameplay-de.mp4](videos/oitc-gameplay-de.mp4) (2:01.4) |
| Trickjump gameplay (cut to the beat; music: wahke – Weightless) | [trickjump-gameplay.mp4](videos/trickjump-gameplay.mp4) (1:40.0) | [trickjump-gameplay-de.mp4](videos/trickjump-gameplay-de.mp4) (1:40.0) |
| Last Man Standing gameplay (cut to the beat; music: wahke – Last Heartbeat) | [lms-gameplay.mp4](videos/lms-gameplay.mp4) (2:19.8) | [lms-gameplay-de.mp4](videos/lms-gameplay-de.mp4) (2:19.8) |
| 1v1 Duel gameplay (cut to the beat; music: wahke – High Noon Arena) | [duel-gameplay.mp4](videos/duel-gameplay.mp4) (1:52.4) | [duel-gameplay-de.mp4](videos/duel-gameplay-de.mp4) (1:52.4) |
| Juggernaut gameplay, new in v0.25.0 (cut to the beat; music: wahke – Iron Colossus) | [juggernaut-gameplay.mp4](videos/juggernaut-gameplay.mp4) (1:43.0) | [juggernaut-gameplay-de.mp4](videos/juggernaut-gameplay-de.mp4) (1:43.0) |
| Blueprint gameplay, new in v0.25.0 (cut to the beat; music: wahke – Forge the Front) | [blueprint-gameplay.mp4](videos/blueprint-gameplay.mp4) (1:25.0) | [blueprint-gameplay-de.mp4](videos/blueprint-gameplay-de.mp4) (1:25.0) |
| Freeze Tag gameplay, new in v0.25.0 (cut to the beat; music: wahke – Thaw the Line) | [freezetag-gameplay.mp4](videos/freezetag-gameplay.mp4) (1:55.9) | [freezetag-gameplay-de.mp4](videos/freezetag-gameplay-de.mp4) (1:55.9) |
| Game modes trailer "Frontline Rising": all ten game modes (cut to the beat; music: wahke – Frontline Rising) | [trailer-frontline.mp4](videos/trailer-frontline.mp4) (3:09.6) | [trailer-frontline-de.mp4](videos/trailer-frontline-de.mp4) (3:09.6) |
| Cinematic trailer (music: wahke – Last Light Over Oasis); one cut with English cards for both languages, the intro trailer of vanguardmod.com; 92.4 MB, a release asset, not in git ([details](videos/INDEX.md#cinematic-trailer-last-light-over-oasis)) | [trailer-cinematic.mp4](https://github.com/vanguardmod/vanguard-media/releases/download/trailer-cinematic-2/trailer-cinematic.mp4) (2:54.4) | same file |
| Trailer: hub, Gun Game, trip mine, Hide 'n Seek, chat | [trailer.mp4](videos/trailer.mp4) (80.6 s) | [trailer-de.mp4](videos/trailer-de.mp4) (80.6 s) |
| Gun Game: step HUD, LAST STEP, round banner | [fun-modes-gun-game.mp4](videos/fun-modes-gun-game.mp4) (25.7 s) | [fun-modes-gun-game-de.mp4](videos/fun-modes-gun-game-de.mp4) (25.6 s) |
| Trip mine: place, arm with the pliers, a bot trips it | [fun-modes-trip-mine.mp4](videos/fun-modes-trip-mine.mp4) (15.1 s) | [fun-modes-trip-mine-de.mp4](videos/fun-modes-trip-mine-de.mp4) (15.1 s) |
| Hide 'n Seek: hide phase, F5 hider cam, visibility meter | [fun-modes-hns-hidecam.mp4](videos/fun-modes-hns-hidecam.mp4) (20.5 s) | [fun-modes-hns-hidecam-de.mp4](videos/fun-modes-hns-hidecam-de.mp4) (20.8 s) |
| Menus: server hub, browser favourites, join, ESC menu, VOTE, SERVER INFO | [menus-walkthrough.mp4](videos/menus-walkthrough.mp4) (20.3 s) | [menus-walkthrough-de.mp4](videos/menus-walkthrough-de.mp4) (22.9 s, without VOTE) |
| Chat: all / team / fireteam, typing bar, looks A / B / C | [chat-styles.mp4](videos/chat-styles.mp4) (36.3 s) | [chat-styles-de.mp4](videos/chat-styles-de.mp4) (38.6 s) |

[![Music trailer](videos/trailer-music.png)](https://vanguardmod.github.io/vanguard-media/)
(file on GitHub: [trailer-music.mp4](videos/trailer-music.mp4))

The pipeline (test rig, frame-exact demo render, live capture, ffmpeg
encode, check sheet, trailer) is in [`tools/video/`](tools/video/README.md).

**Deutsch:** Kurze Feature-Clips und ein Trailer mit Spielsound sowie ein
Musik-Trailer im Takt der Musik (Musik: Anton Vlasov – Trap Epic, Pixabay; Mod
v0.19.0) und ein Verstecken-Gameplay-Video (Hide 'n Seek, Musik: Elijah K – The
Moment of Truth, Pixabay; Mod v0.19.1) und ein Zombie-Gameplay-Video (Musik: Alex Morgan – Gaming Stream (Arcade Session), Pixabay; Mod v0.20.0) und ein Gun-Game-Gameplay-Video (Musik: ikoliks_aj – Gaming Music, Pixabay; Mod v0.20.1) und ein One-in-the-Chamber-Gameplay-Video (Musik: lnplusmusic – Phonk, Pixabay; Mod v0.22.0, mit deutschem Spiel-HUD) und Gameplay-Videos zu Trickjump, Last Man Standing und 1v1 Duell (Musik: wahke – Weightless, Last Heartbeat und High Noon Arena, eigene Songs des Projektinhabers; Mod v0.24.1, mit deutschem Spiel-HUD) und zu den neuen Modi von v0.25.0, Juggernaut, Blueprint und Freeze Tag (Musik: wahke – Iron Colossus, Forge the Front und Thaw the Line; verfügbar ab v0.25.0) und ein Trailer mit allen zehn Spielmodi (Musik: wahke – Frontline Rising), jeweils englisch und deutsch (das deutsche Menü-Video ohne die
Abstimmungsseite). Dazu der Kino-Trailer (Musik: wahke – Last Light Over Oasis; eine Fassung mit englischen Texttafeln für beide Sprachen, Intro-Trailer von vanguardmod.com), der wegen seiner Größe als Release-Asset bereitliegt, nicht im Git. Wie sie entstehen: [`tools/video/`](tools/video/README.md).
Im Browser ansehen (auch auf dem Handy): <https://vanguardmod.github.io/vanguard-media/de/>
– die Seite spielt die 720p-Kopien, „1080p herunterladen“ lädt die 1080p-Datei aus diesem Repository.

## Making assets (models, textures, sounds)

New 3D models, textures and sounds for the mod (first job: the Venom
rotary gun) follow [`tools/ASSET-GUIDE.md`](tools/ASSET-GUIDE.md): which
tools to use (linked to their official pages, licence and platform noted),
what ET: Legacy expects from MD3, TGA and WAV files, the Venom checklist,
and the rules on origin and licence. The check scripts next to it test an
asset before it goes into the mod pk3.

**Deutsch:** Neue Modelle, Texturen und Sounds für die Mod (erster Auftrag:
die Rotationskanone Venom) richten sich nach
[`tools/ASSET-GUIDE.de.md`](tools/ASSET-GUIDE.de.md): welche Werkzeuge
(verlinkt auf die offiziellen Seiten, mit Lizenz und Plattform), was
ET: Legacy von MD3-, TGA- und WAV-Dateien erwartet, die Venom-Checkliste und
die Regeln zu Herkunft und Lizenz. Die Prüfskripte daneben testen ein Asset,
bevor es ins Mod-pk3 kommt.

This repository never contains third-party programs, add-ons or game
assets; the guide only links to the official sources.

## Contributing and changes

- What changed: [`CHANGELOG.md`](CHANGELOG.md).
- How to add or replace a screenshot: [`CONTRIBUTING.md`](CONTRIBUTING.md)
  (Deutsch: [`CONTRIBUTING.de.md`](CONTRIBUTING.de.md)); general rules for
  all VanguardMod repositories: the
  [organisation guide](https://github.com/vanguardmod/.github/blob/main/CONTRIBUTING.md).

## Project repositories

<!-- Keep this table identical in every public VanguardMod README
     (vanguard, docs, server-tools, media, pterodactyl, org profile);
     only public repositories, the website and the manual. -->

| Repo | What |
|---|---|
| [vanguardmod/vanguard-mod](https://github.com/vanguardmod/vanguard-mod) | The mod. GPL-3.0-or-later. Releases: <https://github.com/vanguardmod/vanguard-mod/releases> |
| [vanguardmod/vanguard-manual](https://github.com/vanguardmod/vanguard-manual) | The manual, English and German (AsciiDoc → PDF/HTML). Releases: <https://github.com/vanguardmod/vanguard-manual/releases> |
| [vanguardmod/vanguard-tools](https://github.com/vanguardmod/vanguard-tools) | Tools for server operators: the config builder (GUI + CLI for `server.cfg`), the updater `vanguard-update`, the stats-shipper (finished matches to vanguardmod.com) and the configuration of the official servers |
| [vanguardmod/vanguard-egg](https://github.com/vanguardmod/vanguard-egg) | Pterodactyl egg and Docker image (`ghcr.io/vanguardmod/gameserver`) for VanguardMod game servers. MIT |
| [vanguardmod/vanguard-media](https://github.com/vanguardmod/vanguard-media) | Screenshots and GIFs used by the manual, the website and these READMEs, the videos (trailer, gameplay videos and feature clips; player: <https://vanguardmod.github.io/vanguard-media/>), plus the asset guide and check scripts for model, texture and sound makers (this repository). All rights reserved (check scripts: MIT) |
| [vanguardmod.com](https://vanguardmod.com) | Website. Downloads, online manual, public server list and the global ban list are being rolled out (the live site still shows "coming soon") |
| [YouTube: @vanguardmod](https://youtube.com/@vanguardmod) | Official YouTube channel (English): trailers, gameplay videos of the game modes and feature clips. The same videos (EN + DE) are on the media repo's player page |

## Copyright

Copyright © VanguardMod. All rights reserved.

The screenshots and media in this repository belong to the VanguardMod
project. They are **not** covered by the GPL of the mod or the manual.
VanguardMod's own manual ([vanguardmod/vanguard-manual](https://github.com/vanguardmod/vanguard-manual))
and website use them with the project's permission. Anyone else (press,
reviews, community sites) needs permission first; ask on the
[VanguardMod Discord](https://vanguardmod.com/discord) or, once the site is
live, via the issue tracker on [vanguardmod.com](https://vanguardmod.com).

Exception: the scripts in [`tools/`](tools/) (`*.py`, including the tests)
are our own code under the MIT licence (header in each file). The asset
guide itself is part of the media and covered by the notice above.

Music: the music trailers `videos/trailer-music{,-de}.mp4` (and their 720p
copies `-720p.mp4`, also on the player site) use the track
"Trap Epic" by Anton Vlasov ([Pixabay](https://pixabay.com/music/trap-trap-epic-15586/)) under the
[Pixabay Content License](https://pixabay.com/service/license-summary/). The Hide 'n Seek gameplay
videos `videos/hns-gameplay{,-de}{,-720p}.mp4` use "The Moment of Truth"
by Elijah K ([Pixabay](https://pixabay.com/music/trap-the-moment-of-truth-hard-trap-beat-x27long-versionx27-639055/)) under the same licence. The Zombie gameplay videos `videos/zombie-gameplay{,-de}{,-720p}.mp4` use "Gaming Stream (Arcade Session)" by Alex Morgan ([Pixabay](https://pixabay.com/music/synthwave-gaming-stream-arcade-session-578484/)), under the same licence. The Gun Game gameplay videos `videos/gungame-gameplay{,-de}{,-720p}.mp4` use "Gaming Music" by ikoliks_aj ([Pixabay](https://pixabay.com/music/video-games-gaming-gaming-music-614619/)), under the same licence. The One in the Chamber gameplay videos `videos/oitc-gameplay{,-de}{,-720p}.mp4` use "Phonk" by lnplusmusic ([Pixabay](https://pixabay.com/music/trap-phonk-phonk-phonks-music-278934/)), under the same licence. The notice above covers only our
own footage and text in these videos, not the music; the tracks themselves
are not part of this repository. The Trickjump, Last Man Standing and
1v1 Duel gameplay videos `videos/trickjump-gameplay{,-de}{,-720p}.mp4`,
`videos/lms-gameplay{,-de}{,-720p}.mp4` and
`videos/duel-gameplay{,-de}{,-720p}.mp4` use the songs "Weightless",
"Last Heartbeat" and "High Noon Arena" by wahke, and the Juggernaut,
Blueprint and Freeze Tag gameplay videos
`videos/{juggernaut,blueprint,freezetag}-gameplay{,-de}{,-720p}.mp4` use
"Iron Colossus", "Forge the Front" and "Thaw the Line", and the game modes trailer `videos/trailer-frontline{,-de}{,-720p}.mp4` uses "Frontline Rising", and the cinematic trailer `trailer-cinematic.mp4` (release asset, see `videos/INDEX.md`) uses "Last Light Over Oasis", and the vertical clips in `social/` use these songs too, all by wahke, the project owner, who holds their rights (all
rights reserved; no permission to reuse the music is implied). The songs
are in these videos only, not as separate files.

Game content visible in the screenshots (maps, models, textures, fonts)
remains the property of its respective owners (id Software / Splash Damage,
ET: Legacy contributors); this notice claims no rights to it.
