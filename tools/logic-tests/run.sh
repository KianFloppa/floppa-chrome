#!/usr/bin/env bash
# Runs the boost list checks on Linux (the app itself only builds for Windows).
# Fails if two boosts change the same setting, if a boost touches a never-touch setting
# (sync, Widevine, extension rules), or if the status logic is wrong.
set -euo pipefail
cd "$(dirname "$0")/../.."
OUT=$(mktemp -d)
trap 'rm -rf "$OUT"' EXIT
rustc --edition 2021 --test -O src/boosts.rs -o "$OUT/boosts" 2>/dev/null || rustc --edition 2021 --test src/boosts.rs -o "$OUT/boosts"
"$OUT/boosts" -q && echo "logic tests passed"
