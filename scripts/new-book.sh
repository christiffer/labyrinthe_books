#!/usr/bin/env bash
# Start a new book from a source rulebook: books/<book>/ with book.yaml,
# main.typ, a README, an empty introduction and the cover art.
#
#   scripts/new-book.sh o-insight "Oraculum Insight" "O-Insight/O-Insight 16.3.pdf"
#   COVER_BOTTOM=640 scripts/new-book.sh …   # crop the cover from the page instead
#
# The source path is relative to $LABY_SOURCES (see scripts/source.sh). The
# cover is the art embedded in the source's first page (its strips stacked, the
# logo left out). Look at it. If page 1 has no images, or the result is wrong,
# the cover is page 1 rendered and cropped above its first line of text, or at
# COVER_BOTTOM points from the top when that is set.
# Run `scripts/new-book.sh --cover <book>` to redo only the cover.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
magick() { "$root/scripts/magick.sh" "$@"; } # pinned in scripts/authoring/

cover() {
  local book="$1" pdf dir tmp
  pdf="$("$root/scripts/source.sh" --path "$book")"
  dir="$root/books/$book/assets"
  mkdir -p "$dir"
  tmp="$(mktemp -d)"
  trap 'rm -rf "$tmp"' RETURN
  # The cover art is embedded in page 1 as horizontal strips of one width,
  # top to bottom, beside the smaller Labyrinthe logo. Stacking the strips
  # gives the art as drawn: full resolution, its own proportions (some
  # sources squash it) and without the page border.
  pdfimages -j -f 1 -l 1 "$pdf" "$tmp/i"
  local sizes width
  shopt -s nullglob
  sizes="$(for f in "$tmp"/i-*; do magick identify -format '%w %h %i\n' "$f"; done)"
  # The width with the most pixels is the art's.
  width="$(awk '{a[$1] += $1 * $2} END {for (w in a) print a[w], w}' <<<"$sizes" |
    sort -n | tail -1 | cut -d' ' -f2)"
  [[ -n "$width" && ! -v COVER_BOTTOM ]] || { crop-cover "$book" "$pdf"; return; }
  local strips=()
  mapfile -t strips < <(awk -v w="$width" '$1 == w {print $3}' <<<"$sizes")
  # At most 1600 pixels wide (about 280 dpi on the cover page), and grey, as
  # the art is: colour in it is only JPEG noise.
  magick "${strips[@]}" -append -resize '1600x>' -colorspace Gray \
    -quality 85 "$dir/cover.jpeg"
  echo "Wrote books/$book/assets/cover.jpeg from ${#strips[@]} image(s): look at it."
}

# The fallback when page 1 has no images, or COVER_BOTTOM is set: the page
# rendered and cropped above its first line of text (or at COVER_BOTTOM points
# from the top), then trimmed of white margins.
crop-cover() {
  local book="$1" pdf="$2" dir="$root/books/$book/assets" bottom
  # The top of the first word on page 1, in points.
  bottom="${COVER_BOTTOM:-$(pdftotext -f 1 -l 1 -bbox "$pdf" - |
    grep -m1 -oE 'yMin="[0-9.]+"' | grep -oE '[0-9]+' | head -1)}"
  # pdftoppm crops in pixels at the given resolution.
  local dpi=150 width
  width="$(pdfinfo "$pdf" | awk '/^Page size:/ {print int($3 * 150 / 72)}')"
  pdftoppm -f 1 -l 1 -r "$dpi" -jpeg -jpegopt quality=90 -singlefile \
    -x 0 -y 0 -W "$width" -H "$((bottom * dpi / 72 - 10))" "$pdf" "$dir/cover"
  magick "$dir/cover.jpg" -fuzz 8% -trim +repage -quality 90 "$dir/cover.jpeg"
  rm "$dir/cover.jpg"
  echo "Wrote books/$book/assets/cover.jpeg (page 1 cropped): look at it."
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
title: "${title//\"/\\\"}"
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
