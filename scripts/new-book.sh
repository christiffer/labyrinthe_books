#!/usr/bin/env bash
# Start a new book from a source rulebook: books/<book>/ with book.yaml,
# main.typ, a README, an empty introduction and the cover art.
#
#   scripts/new-book.sh o-insight "Oraculum Insight" "O-Insight/O-Insight 16.3.pdf"
#   COVER_BOTTOM=640 scripts/new-book.sh …   # cut the cover art off higher up
#
# The source path is relative to $LABY_SOURCES (see scripts/source.sh). The
# cover is the source's first page, cropped above its first line of text (or
# at COVER_BOTTOM points from the top), and trimmed of white margins if
# ImageMagick is installed. Look at it:
# if it still holds a logo or text, rerun with a smaller COVER_BOTTOM.
# Run `scripts/new-book.sh --cover <book>` to redo only the cover.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

cover() {
  local book="$1" pdf bottom dir
  pdf="$("$root/scripts/source.sh" --path "$book")"
  dir="$root/books/$book/assets"
  mkdir -p "$dir"
  # The top of the first word on page 1, in points.
  bottom="${COVER_BOTTOM:-$(pdftotext -f 1 -l 1 -bbox "$pdf" - |
    grep -m1 -oE 'yMin="[0-9.]+"' | grep -oE '[0-9]+' | head -1)}"
  # pdftoppm crops in pixels at the given resolution. ImageMagick, if it's
  # installed, also trims the white margins (it isn't a devbox package).
  local dpi=150 width
  width="$(pdfinfo "$pdf" | awk '/^Page size:/ {print int($3 * 150 / 72)}')"
  pdftoppm -f 1 -l 1 -r "$dpi" -jpeg -jpegopt quality=90 -singlefile \
    -x 0 -y 0 -W "$width" -H "$((bottom * dpi / 72 - 10))" "$pdf" "$dir/cover"
  if command -v magick >/dev/null; then
    magick "$dir/cover.jpg" -fuzz 8% -trim +repage -quality 90 "$dir/cover.jpg"
  fi
  mv "$dir/cover.jpg" "$dir/cover.jpeg"
  echo "Wrote books/$book/assets/cover.jpeg: look at it."
}

if [[ "${1:-}" == --cover ]]; then
  cover "$2"
  exit
fi
[[ $# -eq 3 ]] || { sed -n '2,/^set -e/p' "$0" | sed '$d; s/^# \{0,1\}//'; exit 2; }
book="$1" title="$2" src="$3"
dir="$root/books/$book"
[[ "$book" =~ ^[a-z0-9-]+$ ]] || { echo "Book names are kebab-case: $book" >&2; exit 1; }
[[ ! -e "$dir/main.typ" ]] || { echo "books/$book already exists" >&2; exit 1; }

mkdir -p "$dir/chapters" "$dir/text" "$dir/data"
cat >"$dir/book.yaml" <<EOF
# yaml-language-server: \$schema=../lib/schemas/book.schema.json
title: $title
cover: assets/cover.jpeg
source: $src
chapters:
  - intro
  - index
EOF
cat >"$dir/main.typ" <<EOF
#import "/books/lib/book.typ": book-pdf

// Title, cover and chapter order are in book.yaml.
#book-pdf("$book")
EOF
cat >"$dir/chapters/intro.typ" <<'EOF'
#import "/books/lib/markdown.typ": prose

= Introduction

#prose(read("../text/intro.md"))
EOF
: >"$dir/text/intro.md"
cat >"$dir/README.md" <<EOF
# $title

Transcribed from \`$src\`. The book's layout is described in [\`books/README.md\`](../README.md).
EOF
cover "$book"
"$root/scripts/generate.sh" >/dev/null
echo "Created books/$book. Next: scripts/source.sh $book (the page map)."
