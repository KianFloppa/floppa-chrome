# Roadmap

## Phase 1: Floppa Chrome (this app)

Done in v0.1.0: 24 switches, backup, Undo all, self-update, website.

## Phase 2: Floppa Browser (own Chromium build)

Decided on 2026-12-12: built after Floppa Chrome, kept next to Google Chrome instead of replacing it,
because Claude in Chrome, Google sync and Netflix DRM can't work in a custom Chromium build.

Plan:

- Base: ungoogled-chromium patch set (removes Google's background calls at the source)
- Compiler tuning for Zen 4 (Ryzen 7500F): ThinLTO, PGO, `-O3`, AVX2 (Thorium-style). Expected gain: single digits
  up to about 10-15% in benchmarks
- Built-in adblock with Brave's open-source `adblock-rust` engine
- Floppa branding, own defaults and settings page
- Chrome Web Store extension installs through a small helper
- Build: the first build runs on the owner's PC to measure time and disk use (about 100+ GB, several hours),
  then decide whether to automate it with a split multi-stage GitHub Actions build like ungoogled-chromium-windows
- Every Chromium release (about every 4 weeks) and every urgent security fix needs a rebuild
