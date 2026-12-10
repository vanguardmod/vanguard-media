# banners

Rotating server banners (vanguard v0.16.0, `!banner`, admin menu BANNERS
page; manual chapter "Server banners"). Shot on a local rig with the
official fun-server banner file (server-tools
`official-servers/instances/fun/vg_banners.cfg`), `{version}` written
out as `v0.16.0` because the test build reports a git-describe version.
Each banner was shown with `!banner test <n>` from rcon (the console
broadcasts a test to every player). Real client, 1280x720, Omni-bots and
`VGTester` only; every image checked: no cursor, no non-bot name, no
debug output (`cg_drawEnvAwareness 0` hides the stock objective marker),
console only in the console shots.

| File | Shows | Mod version | Map | Cvars | Date |
|---|---|---|---|---|---|
| banners-positions-en.png | Four banner positions at once, `cl_lang en`: top "News, manual and downloads: vanguardmod.com", popup (left) "Fun mode is on: type /vg_funinfo for the active features", centre print (lower middle) "Warmup: 6/16 players - the match starts soon", chat (bottom, SERVER pill of the v0.19.0 chat) "Welcome to VanguardMod | FUN! Map oasis, next battery" - placeholders {hostname} {map} {nextmap} {players} {maxplayers} expanded; sent with `!banner test` from rcon | v0.20.0 release build (server ZIP qagame + `vanguard_v000.020.000.pk3`) | oasis | `vg_fun 1`, 6 bots, Axis engineer, `god`, `nextmap "map battery"` | 2026-12-08 |
| banners-positions-de.png | The same banners with `cl_lang de`: every banner has a `text_de`, the client picks it (News, Handbuch und Downloads / Fun-Modus ist an / Aufwärmphase / Willkommen auf ...) | v0.20.0 release build (server ZIP qagame + `vanguard_v000.020.000.pk3`) | oasis | as above, `cl_lang de` | 2026-12-08 |
| banners-console-en.png | Position "console": the banner goes to the console only (never to the notify lines), `{hostname} - server time {time} - VanguardMod {version} - vanguardmod.com` (sent with `!banner test` from rcon; the line under it is a bot kill message); console crop 1280x88 | v0.20.0 release build (server ZIP qagame + `vanguard_v000.020.000.pk3`) | oasis | `!banner add console ...`, 8 Omni-bots | 2026-12-08 |
| banners-console-de.png | The console banner with `cl_lang de` (Serverzeit); the line above it is the German fun-mode join line | v0.20.0 release build (server ZIP qagame + `vanguard_v000.020.000.pk3`) | oasis | as above, `cl_lang de` | 2026-12-08 |
