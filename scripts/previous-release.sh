#!/usr/bin/env bash
# Print the release that a version's changes are highlighted against: the latest
# full release before it, which is the last signed-off edition. Pre-releases
# (vYY.MM.N-rc1) are skipped, so each one shows every change since then. It
# needn't be in the version's history: the original edition is on a branch of its
# own (scripts/original.sh). Prints nothing, and fails, if there is none.
#
#   scripts/previous-release.sh [tag]    # default: the latest full release
set -euo pipefail

full='^v[0-9]{2}\.[0-9]{2}\.[0-9]+$'
base="${1:-}"
base="${base%%-*}"
{
  git tag -l 'v*' | grep -E "$full" || true
} | sort -V | { [[ -z "$base" ]] && cat || awk -v b="$base" '
  function key(t, p) { split(substr(t, 2), p, "."); return p[1] * 1e8 + p[2] * 1e6 + p[3] }
  key($0) < key(b)'; } | tail -n1 | grep .
