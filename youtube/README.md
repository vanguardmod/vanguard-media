# YouTube upload package

Everything needed to set up the VanguardMod YouTube channel and upload
the videos by hand in YouTube Studio: paste-ready titles, descriptions
with chapters, tags, thumbnails and the channel art.

<!-- Why a package and not an upload script: the channel belongs to the
     owner and is set up by him in YouTube Studio; no API keys or OAuth
     tokens for it exist in any of our repositories, and none should.
     The owner decided 2026-12-08: the channel is ENGLISH ONLY - only
     the EN video versions and EN texts go up. The German videos stay on
     the player site (vanguardmod.github.io/vanguard-media/de/) and GitHub. -->

**English only.** Only the English versions of the videos are uploaded;
all texts here are English.

<!-- Why the address is written here: the owner created the channel on
     2026-12-15 with the first-choice handle, so the placeholder
     <CHANNEL_URL> below is now known; READMEs, the org profile and the
     website link to this address. -->
**Channel:** <https://youtube.com/@vanguardmod> (handle `@vanguardmod`).

## Contents

<!-- Why one folder per video (owner request 2026-12-15): the owner
     uploads by hand and wants everything for one upload in one place,
     to copy from. The <name>.mp4 in each folder is the very same file
     as videos/<name>.mp4 (same bytes: git stores the content once, so
     the repository does not grow); the Pages site never copies youtube/
     (.github/workflows/pages.yml copies only what the pages reference
     in videos/), so the site stays below its 1 GB limit. -->

One folder per video, `youtube/<name>/`, with everything for its upload:

- `<name>.mp4` - the English 1080p video (the same file as `videos/<name>.mp4`);
- `<name>-thumbnail.png` - the thumbnail, 1280x720 PNG, under 2 MB;
- `<name>.md` - the upload text: title, description (chapters included), tags, each in its own block to copy, then the settings, end screen and cards, and the chapters once more to check them.

Download one video straight from GitHub:
`https://github.com/vanguardmod/vanguard-media/raw/main/youtube/<name>/<name>.mp4`.

| Path | What |
|---|---|
| [`channel.md`](channel.md) | Channel name, handle, short and long description, keywords, links |
| [`channel/avatar.png`](channel/avatar.png) | Channel picture, 800x800 (YouTube shows it as a circle; the logo fits inside it) |
| [`channel/banner.png`](channel/banner.png) | Channel banner, 2560x1440; logo, name, tagline and address inside the 1546x423 safe area that every device shows |
| [`trailer-music/`](trailer-music/trailer-music.md) | Music trailer: [`trailer-music.mp4`](trailer-music/trailer-music.mp4), [`trailer-music-thumbnail.png`](trailer-music/trailer-music-thumbnail.png), [`trailer-music.md`](trailer-music/trailer-music.md) |
| [`hns-gameplay/`](hns-gameplay/hns-gameplay.md) | Hide 'n Seek gameplay: [`hns-gameplay.mp4`](hns-gameplay/hns-gameplay.mp4), [`hns-gameplay-thumbnail.png`](hns-gameplay/hns-gameplay-thumbnail.png), [`hns-gameplay.md`](hns-gameplay/hns-gameplay.md) |
| [`zombie-gameplay/`](zombie-gameplay/zombie-gameplay.md) | Zombie gameplay: [`zombie-gameplay.mp4`](zombie-gameplay/zombie-gameplay.mp4), [`zombie-gameplay-thumbnail.png`](zombie-gameplay/zombie-gameplay-thumbnail.png), [`zombie-gameplay.md`](zombie-gameplay/zombie-gameplay.md) |
| [`gungame-gameplay/`](gungame-gameplay/gungame-gameplay.md) | Gun Game gameplay: [`gungame-gameplay.mp4`](gungame-gameplay/gungame-gameplay.mp4), [`gungame-gameplay-thumbnail.png`](gungame-gameplay/gungame-gameplay-thumbnail.png), [`gungame-gameplay.md`](gungame-gameplay/gungame-gameplay.md) |
| [`oitc-gameplay/`](oitc-gameplay/oitc-gameplay.md) | One in the Chamber (built-in game mode since mod v0.22.0): [`oitc-gameplay.mp4`](oitc-gameplay/oitc-gameplay.mp4), [`oitc-gameplay-thumbnail.png`](oitc-gameplay/oitc-gameplay-thumbnail.png), [`oitc-gameplay.md`](oitc-gameplay/oitc-gameplay.md) |
| [`trickjump-gameplay/`](trickjump-gameplay/trickjump-gameplay.md) | Trickjump (game mode since mod v0.21.0): [`trickjump-gameplay.mp4`](trickjump-gameplay/trickjump-gameplay.mp4), [`trickjump-gameplay-thumbnail.png`](trickjump-gameplay/trickjump-gameplay-thumbnail.png), [`trickjump-gameplay.md`](trickjump-gameplay/trickjump-gameplay.md) |
| [`lms-gameplay/`](lms-gameplay/lms-gameplay.md) | Last Man Standing (game mode since mod v0.21.0): [`lms-gameplay.mp4`](lms-gameplay/lms-gameplay.mp4), [`lms-gameplay-thumbnail.png`](lms-gameplay/lms-gameplay-thumbnail.png), [`lms-gameplay.md`](lms-gameplay/lms-gameplay.md) |
| [`duel-gameplay/`](duel-gameplay/duel-gameplay.md) | 1v1 Duel (game mode since mod v0.21.0): [`duel-gameplay.mp4`](duel-gameplay/duel-gameplay.mp4), [`duel-gameplay-thumbnail.png`](duel-gameplay/duel-gameplay-thumbnail.png), [`duel-gameplay.md`](duel-gameplay/duel-gameplay.md) |
| [`juggernaut-gameplay/`](juggernaut-gameplay/juggernaut-gameplay.md) | Juggernaut (new in v0.25.0; publish after the v0.25.0 release): [`juggernaut-gameplay.mp4`](juggernaut-gameplay/juggernaut-gameplay.mp4), [`juggernaut-gameplay-thumbnail.png`](juggernaut-gameplay/juggernaut-gameplay-thumbnail.png), [`juggernaut-gameplay.md`](juggernaut-gameplay/juggernaut-gameplay.md) |
| [`blueprint-gameplay/`](blueprint-gameplay/blueprint-gameplay.md) | Blueprint (new in v0.25.0; publish after the v0.25.0 release): [`blueprint-gameplay.mp4`](blueprint-gameplay/blueprint-gameplay.mp4), [`blueprint-gameplay-thumbnail.png`](blueprint-gameplay/blueprint-gameplay-thumbnail.png), [`blueprint-gameplay.md`](blueprint-gameplay/blueprint-gameplay.md) |
| [`freezetag-gameplay/`](freezetag-gameplay/freezetag-gameplay.md) | Freeze Tag (new in v0.25.0; publish after the v0.25.0 release): [`freezetag-gameplay.mp4`](freezetag-gameplay/freezetag-gameplay.mp4), [`freezetag-gameplay-thumbnail.png`](freezetag-gameplay/freezetag-gameplay-thumbnail.png), [`freezetag-gameplay.md`](freezetag-gameplay/freezetag-gameplay.md) |
| [`trailer-frontline/`](trailer-frontline/trailer-frontline.md) | Game modes trailer "Frontline Rising" (all ten game modes; suggested channel trailer): [`trailer-frontline.mp4`](trailer-frontline/trailer-frontline.mp4), [`trailer-frontline-thumbnail.png`](trailer-frontline/trailer-frontline-thumbnail.png), [`trailer-frontline.md`](trailer-frontline/trailer-frontline.md) |

The videos in the folders are the English 1080p masters of
[`../videos/`](../videos/INDEX.md) (never the `-de` or `-720p` copies,
which are not in `youtube/`). When a video in `videos/` is replaced,
copy it into its folder here too (and check with `sha256sum` that both
are the same).

Thumbnails, banner and avatar are made by
[`tools/video/youtube_art.py`](../tools/video/youtube_art.py) (MIT) from a
still of each English video, the VanguardMod logo and Liberation Sans
Bold (SIL Open Font License 1.1, from the mod's `etmain/fonts/`). Every
image and every source still was checked by eye: no console, cursor,
chat caret, DEVELOPMENT BUILD tag, debug lines, fireteam prompts or
third-party server names; only bot names. The stills: trailer 0:37
(flamethrower, no HUD), Hide 'n Seek 0:28 (no HUD), Zombie 1:46, Gun
Game 1:56.4 (the round banner of a bot), One in the Chamber 1:10.5 (bots charge across the square, a pistol in the foreground).
Trickjump, Last Man Standing and 1v1 Duel take their stills from the
English renders, not from the finished videos, because a caption lies
over the same shot in the video (Trickjump: the record run in third
person, a frame the re-cut no longer uses; Last Man Standing: the round
banner "[BOT]Newbie IS THE LAST MAN STANDING"; 1v1 Duel: the round line
and the queue line on goldrush; Juggernaut: the flamethrower stream with
the banner "87 / 100"; Blueprint: the powered-on structure with "THE
ALLIES WIN THE RACE"; Freeze Tag: the frozen view, the player's own
frozen body in the frost frame, from the live take - that frame is not
in the cut video); the PNGs are ready-made as `<name>-thumbnail.png`
in each folder, see the notes in each video's file.
The game modes trailer's thumbnail was made in the same look from a
Juggernaut still of the goldrush take (bot names only, no version
number), not by `youtube_art.py`.

## Upload order

1. Trailer ([`trailer-music/`](trailer-music/trailer-music.md))
2. Hide 'n Seek ([`hns-gameplay/`](hns-gameplay/hns-gameplay.md))
3. Zombie ([`zombie-gameplay/`](zombie-gameplay/zombie-gameplay.md))
4. Gun Game ([`gungame-gameplay/`](gungame-gameplay/gungame-gameplay.md))
5. One in the Chamber ([`oitc-gameplay/`](oitc-gameplay/oitc-gameplay.md))
6. Trickjump ([`trickjump-gameplay/`](trickjump-gameplay/trickjump-gameplay.md))
7. Last Man Standing ([`lms-gameplay/`](lms-gameplay/lms-gameplay.md))
8. 1v1 Duel ([`duel-gameplay/`](duel-gameplay/duel-gameplay.md))
9. Juggernaut ([`juggernaut-gameplay/`](juggernaut-gameplay/juggernaut-gameplay.md)) - new in v0.25.0; upload any time
10. Blueprint ([`blueprint-gameplay/`](blueprint-gameplay/blueprint-gameplay.md)) - new in v0.25.0; upload any time
11. Freeze Tag ([`freezetag-gameplay/`](freezetag-gameplay/freezetag-gameplay.md)) - new in v0.25.0; upload any time
12. Game modes trailer "Frontline Rising" ([`trailer-frontline/`](trailer-frontline/trailer-frontline.md))

Juggernaut, Blueprint and Freeze Tag are new in v0.25.0: their texts say
"available from v0.25.0", so upload them once v0.25.0 is released.

The trailer goes first so the gameplay videos' cards and end screens
can point to it.

<!-- Why the new trailer is upload 12 and not 1 (2026-12-15): it was made
     after the other eleven and shows all ten game modes, so it fits best
     at the end, where its card can point to the three newest mode videos.
     Being last does not stop it from being the channel trailer. -->

**Channel trailer:** the game modes trailer "Frontline Rising"
(upload 12) is the suggested channel trailer, the video YouTube plays
to visitors who have not subscribed (Customisation > Layout > "Channel
trailer"): it shows all ten game modes in 3:10. The music trailer
(upload 1) stays the first upload and stays in the Trailers playlist. Spread the gameplay videos over a few days if you like
(one per day keeps the channel active); the order stays the same.

## 1. Channel setup (once)

- [ ] Create the channel as a **Brand Account** (YouTube > Settings >
      "Create a new channel" / "Add or manage your channels"), not on a
      personal profile: then more managers can be added later and the
      channel can be handed over without sharing a Google login.
- [ ] Name: **VanguardMod**. Handle: **@vanguardmod** if free (fallbacks
      in [`channel.md`](channel.md)).
- [ ] Customisation > Branding: picture
      [`channel/avatar.png`](channel/avatar.png), banner
      [`channel/banner.png`](channel/banner.png) (check the preview for
      TV / desktop / mobile: the logo and text must be fully visible on
      "mobile"), video watermark optional (the avatar).
- [ ] Customisation > Basic info: description from
      [`channel.md`](channel.md) (short and long), links:
  - Website - https://vanguardmod.com
  - Discord - https://vanguardmod.com/discord
  - GitHub - https://github.com/vanguardmod
- [ ] Settings > Channel > Basic info: country, keywords from
      [`channel.md`](channel.md).
- [ ] Settings > Channel > Advanced settings: audience "No, set this
      channel as not made for kids".
- [ ] Settings > Upload defaults (saves typing for every video):
      category Gaming, language English, licence Standard YouTube
      Licence, visibility Private (publish after the checks below).
- [ ] Verify the channel (phone) so custom thumbnails and videos
      longer than 15 minutes are allowed - without it the thumbnail
      upload is greyed out.
- [ ] Create two playlists: **Trailers** and **Game modes** (both
      public, English).

Channel address to send to the maintainer afterwards (step 4):
`<CHANNEL_URL>`: done, the channel is <https://youtube.com/@vanguardmod>.

## 2. Upload checklist (per video)

Open the video's folder `youtube/<name>/` and its `<name>.md`, and copy
block by block.

- [ ] Upload the **English 1080p video** `<name>.mp4` from the folder.
- [ ] **Title**: the block under "Title" (under 100 characters).
- [ ] **Description**: the whole block under "Description" (chapters
      included; YouTube makes the timestamps clickable chapters).
- [ ] **Thumbnail**: `<name>-thumbnail.png` from the folder.
- [ ] **Playlist**: as in the table of the file (Trailers / Game modes).
- [ ] **Audience**: "No, it's not made for kids".
- [ ] Show more > **Tags**: the block under "Tags".
- [ ] Show more > **Language**: English (video language and title /
      description language).
- [ ] Show more > **Category**: Gaming.
- [ ] Show more > **Licence**: Standard YouTube Licence; allow embedding
      on.
- [ ] Show more > Recording date and location: leave empty.
- [ ] Show more > **Altered content**: "No" (game footage; nothing
      realistic is generated or altered).
- [ ] Show more > Paid promotion: none.
- [ ] Video elements > **Subtitles**: none needed (music only; the
      on-screen captions are burned in).
- [ ] Video elements > **End screen**: from the suggestion in the file
      (Subscribe + next video / playlist), placed over the black end
      card (the last seconds of every video).
- [ ] Video elements > **Cards**: as suggested in the file (only to
      videos that are already uploaded).
- [ ] Checks: wait for the copyright check (see Content ID below).
- [ ] Visibility: Private first, look at the watch page (chapters show
      on the progress bar, thumbnail, links work), then Public.

## 3. Content ID and the music

The first five videos use music from Pixabay under the
[Pixabay Content License](https://pixabay.com/service/license-summary/)
(use in videos allowed, also on YouTube; no
attribution required - we credit anyway). Trickjump, Last Man
Standing, 1v1 Duel, Juggernaut, Blueprint, Freeze Tag and the game modes trailer use songs by wahke, the project owner, who holds
the rights (credited on the end card and in the description):

| Video | Track | Pixabay page |
|---|---|---|
| [Trailer](trailer-music/trailer-music.md) | "Trap Epic" by Anton Vlasov | https://pixabay.com/music/trap-trap-epic-15586/ |
| [Hide 'n Seek](hns-gameplay/hns-gameplay.md) | "The Moment of Truth" (Hard Trap Beat, long version) by Elijah K | https://pixabay.com/music/trap-the-moment-of-truth-hard-trap-beat-x27long-versionx27-639055/ |
| [Zombie](zombie-gameplay/zombie-gameplay.md) | "Gaming Stream (Arcade Session)" by Alex Morgan | https://pixabay.com/music/synthwave-gaming-stream-arcade-session-578484/ |
| [Gun Game](gungame-gameplay/gungame-gameplay.md) | "Gaming Music" by ikoliks_aj | https://pixabay.com/music/video-games-gaming-gaming-music-614619/ |
| [One in the Chamber](oitc-gameplay/oitc-gameplay.md) | "Phonk" by lnplusmusic | https://pixabay.com/music/trap-phonk-phonk-phonks-music-278934/ |
| [Trickjump](trickjump-gameplay/trickjump-gameplay.md) | "Weightless" by wahke (own song) | - |
| [Last Man Standing](lms-gameplay/lms-gameplay.md) | "Last Heartbeat" by wahke (own song) | - |
| [1v1 Duel](duel-gameplay/duel-gameplay.md) | "High Noon Arena" by wahke (own song) | - |
| [Juggernaut](juggernaut-gameplay/juggernaut-gameplay.md) | "Iron Colossus" by wahke (own song) | - |
| [Blueprint](blueprint-gameplay/blueprint-gameplay.md) | "Forge the Front" by wahke (own song) | - |
| [Freeze Tag](freezetag-gameplay/freezetag-gameplay.md) | "Thaw the Line" by wahke (own song) | - |
| [Game modes trailer](trailer-frontline/trailer-frontline.md) | "Frontline Rising" by wahke (own song) | - |

Some Pixabay tracks are also registered with Content ID by third
parties, so a **copyright claim** can appear in the "Checks" step or
later. A claim is not a strike; the video stays up. If one appears:

1. YouTube Studio > Content > the video > "Copyright" > "See details".
2. "Take action" > **Dispute** > reason "I have a licence or written
   permission from the proper rights holder".
3. Explanation (paste, fill in the track):
   ```
   The music is "TRACK" by ARTIST, downloaded from Pixabay and used under the Pixabay Content License (https://pixabay.com/service/license-summary/), which allows its use in videos, including on YouTube. Track page: PIXABAY_LINK
   ```
4. Keep the Pixabay track page and the licence page as proof. If the
   claimant rejects the dispute, tell the maintainer before appealing.

## 4. After the channel exists

- [ ] Send the channel address (`<CHANNEL_URL>`) to the maintainer.
      Only then will the YouTube link be added to the website, the
      READMEs and the GitHub organisation profile - not before, so no
      page links to a channel that does not exist yet.
- [ ] When the website leaves "coming soon", the descriptions can point
      the manual link to the online manual on vanguardmod.com instead of
      the GitHub releases (YouTube allows editing descriptions later).

## Making the images again

```
python3 -m venv /tmp/ytenv && /tmp/ytenv/bin/pip install pillow imageio-ffmpeg
/tmp/ytenv/bin/python tools/video/youtube_art.py --vanguard <vanguard checkout> --media .
```

Then look at every image at full size before committing (the media
rules in the repository README apply).
