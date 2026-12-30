#!/usr/bin/env bash
# Proofread a book against its source rulebook: build it, then print the words
# that differ between the source's PDF pages and the book (scripts/proof.py).
#
#   scripts/proof.sh o-insight 6-9          # check PDF pages 6 to 9 of the source
#   scripts/proof.sh o-insight 6-9 --max 200
#   NO_BUILD=1 scripts/proof.sh o-insight 6-9   # use the existing build/o-insight.pdf
#
# The source is the PDF named by `source` in the book's book.yaml (see
# scripts/source.sh). Differences in punctuation and layout are ignored.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
[[ $# -ge 2 ]] || { sed -n '2,/^set -e/p' "$0" | sed '$d; s/^# \{0,1\}//'; exit 2; }
book="$1" range="$2"
shift 2

pdf="$("$root/scripts/source.sh" --path "$book")"
[[ -n "${NO_BUILD:-}" ]] || "$root/scripts/build.sh" "$book" >/dev/null
title="$(yq -r .title "$root/books/$book/book.yaml")"
exec python3 -I "$root/scripts/proof.py" --title "$title" "$root/build/$book.pdf" "$pdf" "$range" "$@"
