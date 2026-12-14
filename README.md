# Floppa Chrome

Makes Google Chrome more private and faster, using only Chrome's own official settings (enterprise policies).
Google sync, Netflix and Spotify (Widevine), Claude in Chrome and all other extensions keep working.
Every switch can be flipped back, and **Undo all** puts Chrome back exactly how it was.

- Download and patch notes: https://floppachrome.pages.dev
- Windows 10 and 11, needs admin rights (Chrome reads these settings only from `HKEY_LOCAL_MACHINE`)
- License: MIT

## What it changes

32 switches in four groups. The full list with the exact Chrome policy behind each one is in
[research/chrome-policies.md](research/chrome-policies.md).

- **Privacy:** usage and crash reports, visited-page data, connection reports, call log uploads, surveys,
  cloud spell check, Google error-page suggestions, AI training on your data, Chrome feature tests.
  Optional: third-party cookies, local IP in browser calls, search suggestions, page preloading, payment-method checks.
- **Speed:** uBlock Origin Lite adblocker, graphics acceleration always on.
- **While gaming** (Chrome open in the background while you play): Chrome fully closes, background tabs freeze,
  background tab timers slowed, no network or time checks. Optional: Chrome gives way to your game (below-normal
  CPU and low disk priority, audio kept smooth), 4 GB RAM limit, Memory Saver at maximum, removing the local AI model,
  Google Cast off, no autoplay.
- **Less clutter:** promotions and shopping, New Tab cards. Optional: Gemini in Chrome, AI Mode button, Labs icon.

The app shows which settings Chrome already had before Floppa Chrome ("Set before Floppa Chrome") and which
were set differently by another program.

## What it never touches

`SyncDisabled`, `BrowserSignin`, `ComponentUpdatesEnabled` (Widevine), Safe Browsing, password leak detection
and every extension rule. The logic tests fail the release if any boost touches one of them.

## Why not a custom browser (yet)

| | Floppa Chrome (this) | Own Chromium build ("Floppa Browser") |
|---|---|---|
| Claude in Chrome | works | not supported by Anthropic on other Chromium browsers |
| Google sync | works | blocked by Google for all third-party Chromium browsers since March 2021 |
| Netflix / Spotify DRM | works | Widevine needs a license from Google, often breaks |
| Tracking removed | most of it, Chrome still talks to Google for sync and updates | in the code itself |
| Deeper code changes (Rust, compiler tuning) | not possible | possible |
| Upkeep | almost none | rebuild every Chromium release (about every 4 weeks) |

Floppa Browser is planned as phase 2, see [docs/ROADMAP.md](docs/ROADMAP.md).

## Files

| Path | What |
|---|---|
| `src/boosts.rs` | the list of boosts and the pure logic (status, conflict and never-touch checks) |
| `src/chrome.rs` | reading and writing Chrome's policies, backup, Undo all |
| `src/ui.rs` | the window |
| `src/update.rs` | self-update from floppachrome.pages.dev (SHA-256 checked) |
| `src/reg.rs` | small registry wrapper (shared with Floppa Boost) |
| `research/` | policy research with sources |
| `tools/` | logic tests and the website builder |
| `updates/` | the website and update files, served by Cloudflare Pages |

Building and releasing: [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md).

## Support

Floppa Chrome is free and open source, with no ads and no account. If it helps you, you can support the work on [Patreon](https://www.patreon.com/c/kianfloppa).

More free tools: [Floppa Boost](https://floppaboost.pages.dev) (Windows 11 tuning for THE FINALS), [Floppa Crosshair](https://floppacrosshair.pages.dev) (crosshair overlay), [Floppa StreamChat](https://floppastreamchat.pages.dev) (Twitch, YouTube, Kick and TikTok chat in one window).
