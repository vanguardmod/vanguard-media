# website

Screenshots of every page of vanguardmod.com, English and German
(`-de` = German UI). Since staging 665c51b the Filament panels
(`/admin`, `/server-admin`, `/clan-admin`) and the Fortify sign-in pages
follow the visitor's language too, so they have `-de` files as well
(panels: German user-menu switch; sign-in pages: EN/DE switch).
The coming-soon and error 403/419/429/500/503 shots keep their older
commits (those pages did not change).

**Sizes:** desktop shots are the 1280x800 viewport; `-full` is the whole
page at 1280 px width; `-mobile` is a 390x844 phone viewport rendered at
2x (780x1688 px; `-mobile-full` = whole page).

**Data:** "demo" = the site ran locally from the given staging commit
(SQLite, `php artisan migrate --seed`) with a throwaway demo data set:
invented player and clan names, `@example.com` accounts, game servers on
documentation IPs (203.0.113.x / 198.51.100.x, RFC 5737), fake
`WG-XXXX-XXXX` ban ids and GUID hashes, demo tracker issues and news.
Imprint and privacy show the local placeholder text, not the live legal
pages. Release data (news, downloads, manual) is the real public GitHub
data of that day. No real account, e-mail address or IP is shown.
"staging" = the public staging site.

**How reproduced (demo):** worktree of `vanguardmod/website` at the
commit, `.env` from `.env.example` with `DB_CONNECTION=sqlite`,
`APP_DEBUG=false`; `php artisan migrate --seed`, `php artisan docs:sync`,
the demo seed script, `npm run build`, `php artisan serve`. Headless
Firefox 153 ESR driven over its Marionette protocol (no extra tools);
screenshots via `WebDriver:TakeScreenshot` after fonts and images
loaded. Phone shots: the page runs in a 390 px iframe (Firefox headless
has a 500 px minimum window width) at `devPixelsPerPx` 2. Error pages
were triggered for real (hidden tracker project → 403, form without
session → 419, appeal rate limit → 429, unreadable database → 500,
`php artisan down` → 503).

| File | Page (URL path) — what it shows | Lang | Site commit | Data | Date | How reproduced |
|---|---|---|---|---|---|---|
| website-account-de.png | `/de/account` — Account page: profile, password, 2FA, linked player, clan, appeals, server operator, deletion | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-account-full-de.png | `/de/account` — Account page: profile, password, 2FA, linked player, clan, appeals, server operator, deletion | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, full page, 1280 wide |
| website-account-full.png | `/en/account` — Account page: profile, password, 2FA, linked player, clan, appeals, server operator, deletion | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, full page, 1280 wide |
| website-account-mobile-de.png | `/de/account` — Account page: profile, password, 2FA, linked player, clan, appeals, server operator, deletion | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 390x844 phone viewport at 2x (780 px wide) |
| website-account-mobile.png | `/en/account` — Account page: profile, password, 2FA, linked player, clan, appeals, server operator, deletion | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 390x844 phone viewport at 2x (780 px wide) |
| website-account.png | `/en/account` — Account page: profile, password, 2FA, linked player, clan, appeals, server operator, deletion | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-admin-appeal-view-de.png | `/admin/ban-appeals/1` — /admin view of one appeal | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-admin-appeal-view.png | `/admin/ban-appeals/1` — /admin view of one appeal | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-admin-appeals-de.png | `/admin/ban-appeals` — /admin appeals list | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-admin-appeals.png | `/admin/ban-appeals` — /admin appeals list | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-admin-news-de.png | `/admin/news-posts` — /admin news posts | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-admin-news.png | `/admin/news-posts` — /admin news posts | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-admin-pages-de.png | `/admin/page-contents` — /admin pages (imprint/privacy) | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-admin-pages.png | `/admin/page-contents` — /admin pages (imprint/privacy) | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-admin-servers-de.png | `/admin/servers` — /admin servers incl. verification queue and mod-version chips | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-admin-servers-full-de.png | `/admin/servers` — /admin servers incl. verification queue and mod-version chips | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, full page, 1280 wide |
| website-admin-servers.png | `/admin/servers` — /admin servers incl. verification queue and mod-version chips | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-admin-sync-log-de.png | `/admin/tracker-sync-logs` — /admin GitHub sync log | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-admin-sync-log.png | `/admin/tracker-sync-logs` — /admin GitHub sync log | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-admin-tracker-issues-de.png | `/admin/tracker-issues` — /admin tracker issues | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-admin-tracker-issues-full-de.png | `/admin/tracker-issues` — /admin tracker issues | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, full page, 1280 wide |
| website-admin-tracker-issues-full.png | `/admin/tracker-issues` — /admin tracker issues | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, full page, 1280 wide |
| website-admin-tracker-issues.png | `/admin/tracker-issues` — /admin tracker issues | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-admin-tracker-labels-de.png | `/admin/tracker-labels` — /admin tracker labels | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-admin-tracker-labels.png | `/admin/tracker-labels` — /admin tracker labels | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-admin-tracker-projects-de.png | `/admin/tracker-projects` — /admin tracker projects | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-admin-tracker-projects.png | `/admin/tracker-projects` — /admin tracker projects | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-appeal-de.png | `/de/appeal?ban=WG-T9WK-0W99` — Appeal form, ban id pre-filled from the ban page (signed in) | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-appeal-mine-de.png | `/de/appeal/mine` — "My appeals": status of the own appeals | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-appeal-mine.png | `/en/appeal/mine` — "My appeals": status of the own appeals | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-appeal.png | `/en/appeal?ban=WG-T9WK-0W99` — Appeal form, ban id pre-filled from the ban page (signed in) | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-ban-detail-de.png | `/de/bans/WG-WT5C-TEE2` — Ban detail page with the appeal box | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-ban-detail.png | `/en/bans/WG-WT5C-TEE2` — Ban detail page with the appeal box | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-bans-de.png | `/de/bans` — Public ban list with search and tier filter | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-bans-full-de.png | `/de/bans` — Public ban list with search and tier filter | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, full page, 1280 wide |
| website-bans-full.png | `/en/bans` — Public ban list with search and tier filter | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, full page, 1280 wide |
| website-bans-mobile-de.png | `/de/bans` — Public ban list with search and tier filter | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 390x844 phone viewport at 2x (780 px wide) |
| website-bans-mobile.png | `/en/bans` — Public ban list with search and tier filter | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 390x844 phone viewport at 2x (780 px wide) |
| website-bans.png | `/en/bans` — Public ban list with search and tier filter | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-clan-admin-clan-de.png | `/clan-admin/my-clan` — /clan-admin "My clan" | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-clan-admin-clan.png | `/clan-admin/my-clan` — /clan-admin "My clan" | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-clan-admin-dashboard-de.png | `/clan-admin` — /clan-admin dashboard | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-clan-admin-dashboard.png | `/clan-admin` — /clan-admin dashboard | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-clan-admin-invite-modal-de.png | `/clan-admin/invites` — /clan-admin show-once modal with a new invite link (local) | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-clan-admin-invite-modal.png | `/clan-admin/invites` — /clan-admin show-once modal with a new invite link (local) | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-clan-admin-invites-de.png | `/clan-admin/invites` — /clan-admin invite links | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-clan-admin-invites.png | `/clan-admin/invites` — /clan-admin invite links | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-clan-admin-members-de.png | `/clan-admin/members` — /clan-admin members with role actions | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-clan-admin-members.png | `/clan-admin/members` — /clan-admin members with role actions | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-clan-de.png | `/de/clans/eiserne-wolfe` — Clan page with roster | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-clan-invite-de.png | `/de/clan-invite/<token>` — Clan invite page "Join clan" (signed in, not in a clan) | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-clan-invite.png | `/en/clan-invite/<token>` — Clan invite page "Join clan" (signed in, not in a clan) | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-clan.png | `/en/clans/eiserne-wolfe` — Clan page with roster | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-clans-de.png | `/de/clans` — Clan list with search | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-clans.png | `/en/clans` — Clan list with search | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-coming-soon-de.png | `/de` — same, German | DE | staging 2e280d5 | - | 2026-12-05 | coming-soon mode |
| website-coming-soon.png | `/en` with `VGM_COMING_SOON=true` — coming-soon landing page, desktop 1440x900 | EN | staging 2e280d5 | - | 2026-12-05 | coming-soon mode |
| website-docs-chapter-de.png | `/de/docs/installation` — Online manual: a chapter with the side navigation | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-docs-chapter.png | `/en/docs/installation` — Online manual: a chapter with the side navigation | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-docs-de.png | `/de/docs` — Online manual: index with search and chapter cards | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-docs-full-de.png | `/de/docs` — Online manual: index with search and chapter cards | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, full page, 1280 wide |
| website-docs-full.png | `/en/docs` — Online manual: index with search and chapter cards | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, full page, 1280 wide |
| website-docs.png | `/en/docs` — Online manual: index with search and chapter cards | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-downloads-de.png | `/de/downloads` — Downloads: mod, manual and config builder cards | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-downloads-full-de.png | `/de/downloads` — Downloads: mod, manual and config builder cards | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, full page, 1280 wide |
| website-downloads-full.png | `/en/downloads` — Downloads: mod, manual and config builder cards | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, full page, 1280 wide |
| website-downloads.png | `/en/downloads` — Downloads: mod, manual and config builder cards | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-error-403-de.png | `/de/tracker/internal-qa` — Branded error page 403 (hidden tracker project) | DE | staging 138076b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-error-403.png | `/en/tracker/internal-qa` — Branded error page 403 (hidden tracker project) | EN | staging 138076b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-error-404-de.png | `/de/this-page-does-not-exist` — Branded error page 404 | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-error-404.png | `/en/this-page-does-not-exist` — Branded error page 404 | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-error-419-de.png | `POST /de/appeal` — Branded error page 419 (form sent without a session) | DE | staging 138076b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-error-419.png | `POST /en/appeal` — Branded error page 419 (form sent without a session) | EN | staging 138076b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-error-429-de.png | `POST /de/appeal` — Branded error page 429 (appeal rate limit hit) | DE | staging 138076b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-error-429.png | `POST /en/appeal` — Branded error page 429 (appeal rate limit hit) | EN | staging 138076b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-error-500-de.png | `/de/bans` — Branded error page 500 (database made unreadable for the shot) | DE | staging 138076b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-error-500.png | `/en/bans` — Branded error page 500 (database made unreadable for the shot) | EN | staging 138076b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-error-503-de.png | `/de` — Branded error page 503 (`php artisan down`) | DE | staging 138076b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-error-503.png | `/en` — Branded error page 503 (`php artisan down`) | EN | staging 138076b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-features-de.png | `/de/features` — Features page | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-features-full-de.png | `/de/features` — Features page | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, full page, 1280 wide |
| website-features-full.png | `/en/features` — Features page | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, full page, 1280 wide |
| website-features-mobile-de.png | `/de/features` — Features page | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 390x844 phone viewport at 2x (780 px wide) |
| website-features-mobile.png | `/en/features` — Features page | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 390x844 phone viewport at 2x (780 px wide) |
| website-features.png | `/en/features` — Features page | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-forgot-password-de.png | `/forgot-password` — Password reset request | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-forgot-password.png | `/forgot-password` — Password reset request | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-home-de.png | `/de` — Home: hero with download button, live stats, feature cards, latest match | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-home-full-de.png | `/de` — Home: hero with download button, live stats, feature cards, latest match | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, full page, 1280 wide |
| website-home-full.png | `/en` — Home: hero with download button, live stats, feature cards, latest match | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, full page, 1280 wide |
| website-home-mobile-de.png | `/de` — Home: hero with download button, live stats, feature cards, latest match | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 390x844 phone viewport at 2x (780 px wide) |
| website-home-mobile-full-de.png | `/de` — Home: hero with download button, live stats, feature cards, latest match | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 390x844 phone viewport at 2x (780 px wide), full page |
| website-home-mobile-full.png | `/en` — Home: hero with download button, live stats, feature cards, latest match | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 390x844 phone viewport at 2x (780 px wide), full page |
| website-home-mobile.png | `/en` — Home: hero with download button, live stats, feature cards, latest match | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 390x844 phone viewport at 2x (780 px wide) |
| website-home.png | `/en` — Home: hero with download button, live stats, feature cards, latest match | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-imprint-de.png | `/de/imprint` — Imprint (local placeholder text, not the live imprint) | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-imprint.png | `/en/imprint` — Imprint (local placeholder text, not the live imprint) | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-leaderboard-cup-de.png | `/de/leaderboard?mode=cup` — Leaderboard, cup tab (rating) | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-leaderboard-cup-full-de.png | `/de/leaderboard?mode=cup` — Leaderboard, cup tab (rating) | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, full page, 1280 wide |
| website-leaderboard-cup-full.png | `/en/leaderboard?mode=cup` — Leaderboard, cup tab (rating) | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, full page, 1280 wide |
| website-leaderboard-cup.png | `/en/leaderboard?mode=cup` — Leaderboard, cup tab (rating) | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-leaderboard-fun-de.png | `/de/leaderboard?mode=fun` — Leaderboard, fun tab (total score) | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-leaderboard-fun-full-de.png | `/de/leaderboard?mode=fun` — Leaderboard, fun tab (total score) | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, full page, 1280 wide |
| website-leaderboard-fun-full.png | `/en/leaderboard?mode=fun` — Leaderboard, fun tab (total score) | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, full page, 1280 wide |
| website-leaderboard-fun.png | `/en/leaderboard?mode=fun` — Leaderboard, fun tab (total score) | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-login-de.png | `/login` — Sign-in page | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-login.png | `/login` — Sign-in page | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-menu-mobile-de.png | `/de/servers` — Topbar menu opened on a phone (390 px) | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 390x844 phone viewport at 2x (780 px wide) |
| website-menu-mobile.png | `/en/servers` — Topbar menu opened on a phone (390 px) | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 390x844 phone viewport at 2x (780 px wide) |
| website-news-de.png | `/de/news` — News feed: releases from GitHub + team posts, source filter | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-news-full-de.png | `/de/news` — News feed: releases from GitHub + team posts, source filter | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, full page, 1280 wide |
| website-news-full.png | `/en/news` — News feed: releases from GitHub + team posts, source filter | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, full page, 1280 wide |
| website-news-post-de.png | `/de/news/cup-season-1` — A team news post (demo announcement) | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-news-post.png | `/en/news/cup-season-1` — A team news post (demo announcement) | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-news.png | `/en/news` — News feed: releases from GitHub + team posts, source filter | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-player-de.png | `/de/players/18` — Player profile: banned note, cup rating, cup/fun totals, recent matches, rating history | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-player-full-de.png | `/de/players/18` — Player profile: banned note, cup rating, cup/fun totals, recent matches, rating history | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, full page, 1280 wide |
| website-player-full.png | `/en/players/18` — Player profile: banned note, cup rating, cup/fun totals, recent matches, rating history | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, full page, 1280 wide |
| website-player.png | `/en/players/18` — Player profile: banned note, cup rating, cup/fun totals, recent matches, rating history | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-privacy-de.png | `/de/privacy` — Privacy policy (local placeholder text) | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-privacy.png | `/en/privacy` — Privacy policy (local placeholder text) | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-register-de.png | `/register` — Registration page | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-register.png | `/register` — Registration page | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-server-admin-appeals-de.png | `/server-admin/appeals` — /server-admin appeals (status only) | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-server-admin-appeals.png | `/server-admin/appeals` — /server-admin appeals (status only) | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-server-admin-dashboard-de.png | `/server-admin` — /server-admin dashboard tiles | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-server-admin-dashboard.png | `/server-admin` — /server-admin dashboard tiles | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-server-admin-servers-de.png | `/server-admin/my-servers` — /server-admin "My servers" | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-server-admin-servers.png | `/server-admin/my-servers` — /server-admin "My servers" | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-servers-de.png | `/de/servers` — Public server list: address with copy/connect, map, players, version, status | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-servers.png | `/en/servers` — Public server list: address with copy/connect, map, players, version, status | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-tracker-de.png | `/de/tracker` — Issue tracker: project overview | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-tracker-issue-de.png | `/de/tracker/vanguard/1` — Issue detail: body, vote box, labels, comments | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-tracker-issue-full-de.png | `/de/tracker/vanguard/1` — Issue detail: body, vote box, labels, comments | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, full page, 1280 wide |
| website-tracker-issue-full.png | `/en/tracker/vanguard/1` — Issue detail: body, vote box, labels, comments | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, full page, 1280 wide |
| website-tracker-issue.png | `/en/tracker/vanguard/1` — Issue detail: body, vote box, labels, comments | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-tracker-issues-de.png | `/de/tracker/vanguard` — Issue list of a project with filters, votes, labels | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-tracker-issues-full-de.png | `/de/tracker/vanguard` — Issue list of a project with filters, votes, labels | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, full page, 1280 wide |
| website-tracker-issues-full.png | `/en/tracker/vanguard` — Issue list of a project with filters, votes, labels | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, full page, 1280 wide |
| website-tracker-issues.png | `/en/tracker/vanguard` — Issue list of a project with filters, votes, labels | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-tracker-report-de.png | `/de/tracker/vanguard/new` — Report-an-issue form (signed in) | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-tracker-report.png | `/en/tracker/vanguard/new` — Report-an-issue form (signed in) | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-tracker.png | `/en/tracker` — Issue tracker: project overview | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-two-factor-challenge-de.png | `/two-factor-challenge` — 2FA code step after the password | DE | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
| website-two-factor-challenge.png | `/two-factor-challenge` — 2FA code step after the password | EN | staging 665c51b | demo | 2026-12-05 | local demo site, headless Firefox via Marionette, 1280x800 viewport |
