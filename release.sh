#!/usr/bin/env bash
# Builds FloppaChrome.exe and puts it with version.json into updates/ (served by Cloudflare Pages
# at https://floppachrome.pages.dev). Every installed copy updates itself from there on its next start.
# Usage: ./release.sh "what changed (plain language, shown on the website)"
set -euo pipefail
cd "$(dirname "$0")"
# boost list checks: no two boosts change the same setting, nothing touches sync/Widevine/extension rules
./tools/logic-tests/run.sh
cargo build --release
VER=$(grep -m1 '^version' Cargo.toml | cut -d'"' -f2)
cp target/x86_64-pc-windows-gnu/release/FloppaChrome.exe updates/FloppaChrome.exe
SHA=$(sha256sum updates/FloppaChrome.exe | cut -d' ' -f1)
NOTES=${1:-""}
DATE=$(TZ=Europe/Berlin date +%F)
python3 - "$VER" "$SHA" "$NOTES" "$DATE" <<'PY'
import json, sys, os
v, sha, notes, date = sys.argv[1:5]
json.dump({"version": v, "sha256": sha, "file": "FloppaChrome.exe", "notes": notes, "date": date}, open("updates/version.json", "w"), indent=2)
path = "updates/changelog.json"
log = json.load(open(path)) if os.path.exists(path) else []
log = [e for e in log if e.get("version") != v]
log.insert(0, {"version": v, "date": date, "notes": notes})
json.dump(log, open(path, "w"), indent=1, ensure_ascii=False)
PY
python3 tools/build_site.py
python3 tools/seo_check.py updates
python3 tools/csp_check.py --lint updates
echo "released $VER  sha256 $SHA"
