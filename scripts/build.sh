#!/usr/bin/env bash
# Build the rulebooks into build/<book>.pdf.
#
#   scripts/build.sh                 # build every book
#   scripts/build.sh classes races   # build the named books
#   scripts/build.sh --watch classes # rebuild one book on every change
#
# Environment:
#   VERSION  edition printed on the cover (default: `git describe`)
#   DATE     date printed on the cover (default: the current month, e.g. "Dec 2026")
#   OUT_DIR  where the PDFs go (default: build/)
#   STRICT=1 treat Typst warnings (e.g. a missing font) as errors
#
# Run it through devbox (`devbox run build`). That gives you the pinned typst
# and the bundled fonts, and keeps fonts installed on your machine out of the PDF.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
src="$root/typst"
out="${OUT_DIR:-$root/build}"

list_books() {
  # A book entry point is a top-level .typ file that calls the document template.
  grep -l '^#document(' "$src"/*.typ | xargs -n1 basename | sed 's/\.typ$//' | sort
}

mode=compile
if [[ "${1:-}" == "--watch" ]]; then
  mode=watch
  shift
fi

if [[ $# -gt 0 ]]; then
  books=("$@")
else
  mapfile -t books < <(list_books)
fi

if [[ "$mode" == watch && ${#books[@]} -ne 1 ]]; then
  echo "--watch takes exactly one book (one of: $(list_books | tr '\n' ' '))" >&2
  exit 2
fi

version="${VERSION:-$(git -C "$root" describe --tags --always --dirty 2>/dev/null || echo 0.0.0)}"
date="${DATE:-$(LC_ALL=C date '+%b %Y')}"
args=(--root "$src" --input version="$version" --input date="$date")

mkdir -p "$out"
for book in "${books[@]}"; do
  if [[ ! -f "$src/$book.typ" ]]; then
    echo "No such book: $book (one of: $(list_books | tr '\n' ' '))" >&2
    exit 1
  fi
  echo "==> $book ($version, $date)"

  if [[ "$mode" == watch ]]; then
    exec typst watch "${args[@]}" "$src/$book.typ" "$out/$book.pdf"
  fi

  log="$(mktemp)"
  if ! typst compile "${args[@]}" "$src/$book.typ" "$out/$book.pdf" 2>"$log"; then
    cat "$log" >&2
    rm -f "$log"
    exit 1
  fi
  cat "$log" >&2
  if [[ "${STRICT:-}" == 1 ]] && grep -q '^warning' "$log"; then
    rm -f "$log"
    echo "error: $book compiled with warnings (STRICT=1)" >&2
    exit 1
  fi
  rm -f "$log"
done
