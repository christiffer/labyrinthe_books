#!/usr/bin/env bash
# Build the rulebooks into build/<book>.pdf.
#
#   scripts/build.sh                 # build every book
#   scripts/build.sh classes races   # build the named books
#   scripts/build.sh --watch classes # rebuild one book on every change
#
# VERSION and DATE override the edition text printed on the cover:
#   VERSION defaults to `git describe`.
#   DATE defaults to the current month, e.g. "Dec 2026".
#
# Run it through devbox (`devbox run build`). That gives you the pinned typst
# and the bundled fonts, and keeps fonts installed on your machine out of the PDF.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
src="$root/typst"
out="$root/build"

mode=compile
if [[ "${1:-}" == "--watch" ]]; then
  mode=watch
  shift
fi

if [[ $# -gt 0 ]]; then
  books=("$@")
else
  # A book entry point is a top-level .typ file that calls the document template.
  mapfile -t books < <(grep -l '^#document(' "$src"/*.typ | xargs -n1 basename | sed 's/\.typ$//' | sort)
fi

if [[ "$mode" == watch && ${#books[@]} -ne 1 ]]; then
  echo "--watch takes exactly one book (one of: $(grep -l '^#document(' "$src"/*.typ | xargs -n1 basename | sed 's/\.typ$//' | tr '\n' ' '))" >&2
  exit 2
fi

version="${VERSION:-$(git -C "$root" describe --tags --always --dirty 2>/dev/null || echo 0.0.0)}"
date="${DATE:-$(LC_ALL=C date '+%b %Y')}"

mkdir -p "$out"
for book in "${books[@]}"; do
  if [[ ! -f "$src/$book.typ" ]]; then
    echo "No such book: $book (expected $src/$book.typ)" >&2
    exit 1
  fi
  echo "==> $book ($version, $date)"
  typst "$mode" \
    --root "$src" \
    --input version="$version" \
    --input date="$date" \
    "$src/$book.typ" "$out/$book.pdf"
done
