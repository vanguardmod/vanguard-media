# config-builder

| File | Shows | Mod version | Map | Cvars | Date |
|---|---|---|---|---|---|
| config-builder-voting.png | Voting page | Config Builder v0.5.0 | - | defaults | 2026-12-05 |
| config-builder-fun.png | Fun Mode (vg_fun) page with "needs vg_fun=1" hints | Config Builder v0.5.0 | - | defaults | 2026-12-05 |
| config-builder-about.png | About dialog | Config Builder v0.5.0 | - | - | 2026-12-05 |
| config-builder-identity.png | Start page after "Cup / Tournament": search field and tab list, Server Identity fields, live preview (header "Config Builder v0.10.0"), validation | Config Builder v0.10.0 (Go) | - | cup profile | 2026-12-06 |
| config-builder-identity-de.png | Same, German UI | Config Builder v0.10.0 (Go) | - | cup profile, `VGM_LANG=de` | 2026-12-06 |
| config-builder-search.png | Ctrl+F, typed `tyranny`: 8 hits replace the tab list, matching text highlighted, category per hit | Config Builder v0.10.0 (Go) | - | cup profile | 2026-12-06 |
| config-builder-search-de.png | Same, German UI | Config Builder v0.10.0 (Go) | - | cup profile, `VGM_LANG=de` | 2026-12-06 |
| config-builder-search-jump.png | After Enter: Fun Mode page scrolled to `vg_fun_tyranny`, name flashing yellow; the dependent rows greyed with orange "needs vg_fun=1" | Config Builder v0.10.0 (Go) | - | cup profile (`vg_fun 0`) | 2026-12-06 |
| config-builder-search-jump-de.png | Same, German UI ("benötigt vg_fun=1") | Config Builder v0.10.0 (Go) | - | cup profile, `VGM_LANG=de` | 2026-12-06 |
| config-builder-admin-levels.png | Admin levels file page, level 2 Moderator of the default template selected, its permissions ticked | Config Builder v0.10.0 (Go) | - | cup profile, default levels | 2026-12-06 |
| config-builder-admin-levels-de.png | Same, German UI | Config Builder v0.10.0 (Go) | - | cup profile, `VGM_LANG=de` | 2026-12-06 |
| config-builder-validation.png | Network & Netcode page, cup profile with `g_antilag` unticked: validation "0 errors, 1 warning" (sv_fps>=40 without g_antilag), preview gains `g_antilag "0"` | Config Builder v0.10.0 (Go) | - | cup profile, `g_antilag 0` | 2026-12-06 |
| config-builder-validation-de.png | Same, German UI | Config Builder v0.10.0 (Go) | - | cup profile, `g_antilag 0`, `VGM_LANG=de` | 2026-12-06 |

How the v0.10.0 shots are taken (reproducible): a GUI build of
server-tools `main` at VERSION 0.10.0 (`go build ./cmd/vanguard-config-builder`
in `config-builder/`) on Xvfb (1400x900, `+extension GLX`, Mesa llvmpipe),
`FYNE_THEME=light`, `VGM_LANG=en` / `de` and an empty temporary `HOME`
(no saved settings). The window opens at its default 1320x860 at 0,0;
`xdotool` clicks "Cup / Tournament", presses Ctrl+F and types, `xwd -root`
captures, the PNG is cropped to the window. The search-jump shot is the
frame with the yellow name flash, picked from a burst of captures after
Enter. No window manager, so no title bar; no cursor, menus or dialogs
in any shot. The v0.5.0 rows of the table (voting, fun, about)
show the former Python/tkinter UI.
