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

## Contents

| Path | What |
|---|---|
| [`channel.md`](channel.md) | Channel name, handle, short and long description, keywords, links |
| [`channel/avatar.png`](channel/avatar.png) | Channel picture, 800x800 (YouTube shows it as a circle; the logo fits inside it) |
| [`channel/banner.png`](channel/banner.png) | Channel banner, 2560x1440; logo, name, tagline and address inside the 1546x423 safe area that every device shows |
| [`videos/trailer.md`](videos/trailer.md) | Music trailer: title, description with chapters, tags, playlist, end screen |
| [`videos/hns-gameplay.md`](videos/hns-gameplay.md) | Hide 'n Seek gameplay |
| [`videos/zombie-gameplay.md`](videos/zombie-gameplay.md) | Zombie gameplay |
| [`videos/gungame-gameplay.md`](videos/gungame-gameplay.md) | Gun Game gameplay |
| [`videos/oitc-gameplay.md`](videos/oitc-gameplay.md) | One in the Chamber (built-in game mode since mod v0.22.0) |
| [`videos/trickjump-gameplay.md`](videos/trickjump-gameplay.md) | Trickjump (game mode since mod v0.21.0) |
| [`videos/lms-gameplay.md`](videos/lms-gameplay.md) | Last Man Standing (game mode since mod v0.21.0) |
| [`videos/duel-gameplay.md`](videos/duel-gameplay.md) | 1v1 Duel (game mode since mod v0.21.0) |
| [`videos/juggernaut-gameplay.md`](videos/juggernaut-gameplay.md) | Juggernaut (new in v0.25.0; publish after the v0.25.0 release) |
| [`videos/blueprint-gameplay.md`](videos/blueprint-gameplay.md) | Blueprint (new in v0.25.0; publish after the v0.25.0 release) |
| [`videos/freezetag-gameplay.md`](videos/freezetag-gameplay.md) | Freeze Tag (new in v0.25.0; publish after the v0.25.0 release) |
| `thumbnails/<name>.png` | One thumbnail per video, 1280x720 PNG, under 2 MB: [`trailer`](thumbnails/trailer.png), [`hns-gameplay`](thumbnails/hns-gameplay.png), [`zombie-gameplay`](thumbnails/zombie-gameplay.png), [`gungame-gameplay`](thumbnails/gungame-gameplay.png), [`oitc-gameplay`](thumbnails/oitc-gameplay.png), [`trickjump-gameplay`](thumbnails/trickjump-gameplay.png), [`lms-gameplay`](thumbnails/lms-gameplay.png), [`duel-gameplay`](thumbnails/duel-gameplay.png), [`juggernaut-gameplay`](thumbnails/juggernaut-gameplay.png), [`blueprint-gameplay`](thumbnails/blueprint-gameplay.png), [`freezetag-gameplay`](thumbnails/freezetag-gameplay.png) |

The video files themselves are the English 1080p masters in
[`../videos/`](../videos/INDEX.md): `trailer-music.mp4`,
`hns-gameplay.mp4`, `zombie-gameplay.mp4`, `gungame-gameplay.mp4`,
`oitc-gameplay.mp4`, `trickjump-gameplay.mp4`, `lms-gameplay.mp4`,
`duel-gameplay.mp4`, `juggernaut-gameplay.mp4`, `blueprint-gameplay.mp4`,
`freezetag-gameplay.mp4` (never the `-de` or `-720p` copies).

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
in the cut video); the PNGs are ready-made in
`thumbnails/`, see the notes in each video's file.

## Upload order

1. Trailer (`trailer-music.mp4`)
2. Hide 'n Seek (`hns-gameplay.mp4`)
3. Zombie (`zombie-gameplay.mp4`)
4. Gun Game (`gungame-gameplay.mp4`)
5. One in the Chamber (`oitc-gameplay.mp4`)
6. Trickjump (`trickjump-gameplay.mp4`)
7. Last Man Standing (`lms-gameplay.mp4`)
8. 1v1 Duel (`duel-gameplay.mp4`)
9. Juggernaut (`juggernaut-gameplay.mp4`) - only after the v0.25.0 release
10. Blueprint (`blueprint-gameplay.mp4`) - only after the v0.25.0 release
11. Freeze Tag (`freezetag-gameplay.mp4`) - only after the v0.25.0 release

Juggernaut, Blueprint and Freeze Tag are new in v0.25.0: their texts say
"available from v0.25.0", so upload them once v0.25.0 is released.

The trailer goes first so the gameplay videos' cards and end screens
can point to it. Spread the gameplay videos over a few days if you like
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
`<CHANNEL_URL>` (e.g. `https://www.youtube.com/@vanguardmod`).

## 2. Upload checklist (per video)

Open the video's file in [`videos/`](videos/) and copy field by field.

- [ ] Upload the **English 1080p master** from `../videos/`.
- [ ] **Title**: the block under "Title" (under 100 characters).
- [ ] **Description**: the whole block under "Description" (chapters
      included; YouTube makes the timestamps clickable chapters).
- [ ] **Thumbnail**: `thumbnails/<name>.png`.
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
Standing, 1v1 Duel, Juggernaut, Blueprint and Freeze Tag use songs by wahke, the project owner, who holds
the rights (credited on the end card and in the description):

| Video | Track | Pixabay page |
|---|---|---|
| Trailer | "Trap Epic" by Anton Vlasov | https://pixabay.com/music/trap-trap-epic-15586/ |
| Hide 'n Seek | "The Moment of Truth" (Hard Trap Beat, long version) by Elijah K | https://pixabay.com/music/trap-the-moment-of-truth-hard-trap-beat-x27long-versionx27-639055/ |
| Zombie | "Gaming Stream (Arcade Session)" by Alex Morgan | https://pixabay.com/music/synthwave-gaming-stream-arcade-session-578484/ |
| Gun Game | "Gaming Music" by ikoliks_aj | https://pixabay.com/music/video-games-gaming-gaming-music-614619/ |
| One in the Chamber | "Phonk" by lnplusmusic | https://pixabay.com/music/trap-phonk-phonk-phonks-music-278934/ |
| Trickjump | "Weightless" by wahke (own song) | - |
| Last Man Standing | "Last Heartbeat" by wahke (own song) | - |
| 1v1 Duel | "High Noon Arena" by wahke (own song) | - |
| Juggernaut | "Iron Colossus" by wahke (own song) | - |
| Blueprint | "Forge the Front" by wahke (own song) | - |
| Freeze Tag | "Thaw the Line" by wahke (own song) | - |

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
