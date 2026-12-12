# Development

## Build

The app is cross-compiled for Windows from Linux.

```
rustup target add x86_64-pc-windows-gnu
apt-get install gcc-mingw-w64-x86-64      # linker and windres for the icon/version resource
cargo build --release                      # target is set in .cargo/config.toml
```

Output: `target/x86_64-pc-windows-gnu/release/FloppaChrome.exe`.

## Tests

`./tools/logic-tests/run.sh` compiles `src/boosts.rs` on its own and runs its tests:

- no two boosts change the same registry value
- no boost touches a never-touch setting (`boosts::NEVER_TOUCH`: sync, sign-in, Widevine, Safe Browsing, extension rules)
- recommended boosts have no warning (anything with a trade-off is optional)
- the On / Off / Mixed status logic

## Adding a boost

1. Check the policy in Chromium's `components/policy/resources/templates/policy_definitions/`:
   exact name, type, values, `supported_on` for `chrome.*` or `chrome.win`, and that it is not `deprecated`.
2. Add a row to `research/chrome-policies.md`.
3. Add a `Boost` to `ALL` in `src/boosts.rs`. Anything with a downside gets `recommended: false` and a `warning`.
4. `./tools/logic-tests/run.sh`

## How a change works

- `chrome::apply` saves the current value of each setting to `C:\ProgramData\FloppaChrome\backup.json`
  (only the first time, so it always holds the value from before Floppa Chrome), then writes the new value.
- `chrome::revert` and `chrome::undo_all` write the backed-up values back (or delete the value if there was
  none) and remove empty policy keys, so Chrome no longer says it is managed.
- `first_scan.json` remembers which boosts were already on before Floppa Chrome ever ran.
- `settings.json` holds the "Check automatically" switch for updates.

## Release

```
./release.sh "what changed, in plain language"
git add -A && git commit -m "v0.x.y" && git push
```

`release.sh` runs the tests, builds, copies the exe to `updates/`, writes `version.json` (version, SHA-256,
notes, date) and `changelog.json`, and regenerates the website (`tools/build_site.py`).
Cloudflare Pages (project `floppachrome`, output folder `updates/`) deploys on every push to `main`.
Installed copies check `https://floppachrome.pages.dev/version.json` on start, download the exe, verify the
SHA-256 and restart into the new version.
