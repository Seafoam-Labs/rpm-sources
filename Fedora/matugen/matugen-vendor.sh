#!/usr/bin/bash
# Create matugen-<version>-vendor.tar.xz (Source1 of matugen.spec).
# Usage: ./matugen-vendor.sh [version]      (needs git, cargo, tar, xz)
set -euo pipefail

version=${1:-4.2.0}
output=$PWD/matugen-$version-vendor.tar.xz
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

git clone --quiet --depth 1 --branch "v$version" \
    https://github.com/InioX/matugen.git "$work/matugen"
(
    cd "$work/matugen"
    cargo vendor --locked "$work/vendor" >/dev/null
)
tar -C "$work" --sort=name --owner=0 --group=0 --numeric-owner \
    --mtime="@${SOURCE_DATE_EPOCH:-0}" -cJf "$output" vendor
echo "Wrote $output"
