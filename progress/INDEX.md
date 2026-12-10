# progress

XP save, prestige and skill rating (ETLegacy features that the VanguardMod
release builds carry since mod v0.15.0). Shot on the v0.15.0 release rig
(release/v0.15.0 CI build, Linux client, Xvfb 1280x720) with VGTester and
11 Omni-bots.

| File | Shows | Mod version | Map | Cvars | Date |
|---|---|---|---|---|---|
| progress-skill-rating.png | Scoreboard (TAB, the default "Skill Rating view"): column SR per player, each team's win probability in the header (percent after the team name) and the MAP BIAS of the side; the v0.18.0+ scoreboard look (mission time, map, config line, spectator row, legend) | v0.20.0 release build (server ZIP qagame + `vanguard_v000.020.000.pk3`) | oasis | `g_skillRating 2`, `g_prestige 1`, `vg_fun 1`, 8 Omni-bots, VGTester Axis medic | 2026-12-08 |
| progress-skill-rating-de.png | Same, German client (`cl_lang de`): "ACHSE", "KARTENVORTEIL", "Konfiguration", German hint line | v0.20.0 release build | oasis | as above, `cl_lang de` | 2026-12-08 |
| progress-prestige.png | Scoreboard "Prestige view" (double-TAB, then hold TAB): prestige column with the ring icon and the team prestige sums in the header (0 for every player on this fresh rig) | v0.20.0 release build | oasis | as above | 2026-12-08 |
| progress-prestige-de.png | Same, German client ("PRESTIGE", "keine" spectators) | v0.20.0 release build | oasis | as above, `cl_lang de` | 2026-12-08 |
