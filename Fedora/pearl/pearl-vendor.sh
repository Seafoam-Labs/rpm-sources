#!/usr/bin/bash
# Create pearl-<version>-vendor.tar.xz (Source6 of pearl.spec).
# Only needed for "--with rust_example": the crates of the counter-rust
# example plugin, vendored for every target so the offline wasm32-wasip2
# build can resolve the complete lockfile.
#
# Usage: ./pearl-vendor.sh [version]      (needs git, cargo, tar, xz)
set -euo pipefail

version=${1:-0.2.9}
output=$PWD/pearl-$version-vendor.tar.xz
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

git clone --quiet --depth 1 --branch "v$version" \
    https://github.com/Seafoam-Labs/pearl.git "$work/pearl"
(
    cd "$work/pearl/plugins/examples/counter-rust"
    cargo vendor --locked "$work/vendor" >/dev/null
)
tar -C "$work" --sort=name --owner=0 --group=0 --numeric-owner \
    --mtime="@${SOURCE_DATE_EPOCH:-0}" -cJf "$output" vendor
echo "Wrote $output"
