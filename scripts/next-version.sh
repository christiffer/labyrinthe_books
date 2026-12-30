#!/usr/bin/env bash
# Print the next release tag, vYY.MM.N: N is one more than the highest full
# release of the current (UTC) month, or 1 for the month's first. With --pre,
# the next pre-release of that version: vYY.MM.N-rc1, then -rc2, … The full
# release that follows them, once they are signed off, is vYY.MM.N.
#
#   scripts/next-version.sh          # e.g. v26.12.3
#   scripts/next-version.sh --pre    # e.g. v26.12.3-rc1
#   MONTH=27.01 scripts/next-version.sh
set -euo pipefail

pre=""
case "${1:-}" in
  --pre) pre=1 ;;
  "") ;;
  *) echo "usage: $0 [--pre]" >&2; exit 2 ;;
esac

ym="${MONTH:-$(date -u +%y.%m)}"
tags="$(git tag -l "v$ym.*")"
last=$(sed -nE "s/^v${ym//./\\.}\.([0-9]+)$/\1/p" <<<"$tags" | sort -n | tail -n1)
# A pre-release tagged by hand may already be of a later version.
last_pre=$(sed -nE "s/^v${ym//./\\.}\.([0-9]+)-.*$/\1/p" <<<"$tags" | sort -n | tail -n1)
n=$((${last:-0} + 1))
((${last_pre:-0} > n)) && n="$last_pre"
if [[ -n "$pre" ]]; then
  rc=$(sed -nE "s/^v${ym//./\\.}\.$n-rc([0-9]+)$/\1/p" <<<"$tags" | sort -n | tail -n1)
  echo "v$ym.$n-rc$((${rc:-0} + 1))"
else
  echo "v$ym.$n"
fi
