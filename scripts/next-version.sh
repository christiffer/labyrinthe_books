#!/usr/bin/env bash
# Print the next release tag, vYY.MM.N: N is one more than the highest existing
# vYY.MM.N tag for the current (UTC) month, or 1 for the month's first release.
# Pre-release tags (vYY.MM.N-rc1) count towards N.
#
#   scripts/next-version.sh          # e.g. v26.12.3
#   MONTH=27.01 scripts/next-version.sh
set -euo pipefail

ym="${MONTH:-$(date -u +%y.%m)}"
last=$(git tag -l "v$ym.*" |
  sed -nE "s/^v${ym//./\\.}\.([0-9]+)(-.*)?$/\1/p" |
  sort -n | tail -n1)
echo "v$ym.$((${last:-0} + 1))"
