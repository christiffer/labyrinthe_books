#!/usr/bin/env bash
# Print a book's source rulebook (the PDF named by `source` in its book.yaml) as
# compact text, for transcribing it without opening the PDF.
#
#   scripts/source.sh o-insight          # a page map: each PDF page's printed number and first line
#   scripts/source.sh o-insight 6-9      # the text of PDF pages 6 to 9
#   scripts/source.sh o-insight 6        # one page
#   scripts/source.sh --path o-insight   # the PDF's path
#   scripts/source.sh --image o-insight 8  # render PDF page 8 to build/source/, print its path
#
# Pages are PDF pages, which can differ from the printed page numbers (the
# printed number is the "~ N ~" footer). Table cells and other text more than
# two spaces apart are joined with " | ", and blank lines are dropped.
#
# Table cells that span several lines lose their rows in the text: the level
# number sits on one of the lines. Look at the page image (--image, 100 dpi,
# about as many tokens as the page's text) when that matters.
#
# Environment:
#   LABY_SOURCES  the folder the `source` paths are relative to
#                 (default: ~/Nextcloud/Rulebooks/Labyrinthe)
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

source_pdf() {
  local yaml="$root/books/$1/book.yaml" rel
  [[ -f "$yaml" ]] || { echo "No such book: $1" >&2; exit 1; }
  rel="$(yq -r '.source // ""' "$yaml")"
  [[ -n "$rel" ]] || { echo "books/$1/book.yaml has no source" >&2; exit 1; }
  local pdf="${LABY_SOURCES:-$HOME/Nextcloud/Rulebooks/Labyrinthe}/$rel"
  [[ -f "$pdf" ]] || { echo "Source not found: $pdf (set LABY_SOURCES)" >&2; exit 1; }
  printf '%s\n' "$pdf"
}

if [[ "${1:-}" == --path ]]; then
  source_pdf "$2"
  exit
fi
if [[ "${1:-}" == --image ]]; then
  out="$root/build/source/$2-p$3"
  mkdir -p "$root/build/source"
  pdftoppm -f "$3" -l "$3" -r "${DPI:-100}" -png -singlefile "$(source_pdf "$2")" "$out"
  echo "$out.png"
  exit
fi
[[ $# -ge 1 ]] || { sed -n '2,/^set -e/p' "$0" | sed '$d; s/^# \{0,1\}//'; exit 2; }

pdf="$(source_pdf "$1")"
pages="$(pdfinfo "$pdf" | awk '/^Pages:/ {print $2}')"

# One page's compact text: no indentation or trailing space, wide gaps as " | ".
compact() {
  sed -E 's/^[[:space:]]+//; s/[[:space:]]+$//; s/\.{4,}/ /g; s/ {3,}/ | /g' | grep -v '^$' || true
}

if [[ $# -eq 1 ]]; then
  for ((p = 1; p <= pages; p++)); do
    text="$(pdftotext -f "$p" -l "$p" -layout "$pdf" - | compact)"
    printed="$(grep -oE '^~ ?[0-9]+ ?~$' <<<"$text" | tr -d '~ ' | tail -1 || true)"
    first="$(grep -vE '^~ ?[0-9]+ ?~$' <<<"$text" | head -1 | cut -c1-70 || true)"
    printf '%3d  %3s  %s\n' "$p" "${printed:--}" "$first"
  done
  exit
fi

first="${2%-*}" last="${2#*-}"
for ((p = first; p <= last; p++)); do
  echo "=== PDF page $p"
  pdftotext -f "$p" -l "$p" -layout "$pdf" - | compact
done
