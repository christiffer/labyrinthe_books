#!/usr/bin/env bash
# Build the web site into build/site/: every book as HTML pages (books/site.typ,
# Typst's bundle export), each book's PDF, and a Pagefind search index.
#
#   scripts/site.sh           # build the site
#   scripts/site.sh --serve   # build it and serve it at http://localhost:1414
#   scripts/site.sh --watch   # rebuild the pages on every change and serve them
#                             # with live reload (http://localhost:3000). Only
#                             # the pages: no search or PDFs.
#
# Environment:
#   VERSION, DATE  the edition, as for build.sh
#   OUT_DIR        where the site goes (default: build/site/)
#   PDF_DIR        take the books' PDFs from <PDF_DIR>/<book>.pdf instead of
#                  building them. They must be built from the same tree with
#                  the same VERSION and DATE (`devbox run check` does this).
#   STRICT=1       fail on Typst warnings, except the "export is experimental"
#                  ones. A "was ignored during HTML export" warning means a
#                  page lost content.
#
# Search loads its index with fetch(), so it only works when the site is served
# (--serve, or GitHub Pages), not opened as files.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
out="${OUT_DIR:-$root/build/site}"
# shellcheck source=scripts/env.sh
source "$root/scripts/env.sh"

mode=build
case "${1:-}" in
  --serve) mode=serve ;;
  --watch) mode=watch ;;
  "") ;;
  *) echo "usage: $0 [--serve | --watch]" >&2; exit 2 ;;
esac

mapfile -t books < <(list_books)
args=(
  --root "$root" --features html,bundle --format bundle
  --input books="$(IFS=,; echo "${books[*]}")"
  --input version="$version" --input date="$date"
)

echo "==> site ($version, $date): ${books[*]}"
rm -rf "$out"
mkdir -p "$out"

if [[ $mode == watch ]]; then
  exec typst watch "${args[@]}" "$root/books/site.typ" "$out"
fi

log="$(mktemp)"
trap 'rm -f "$log"' EXIT
if ! typst compile "${args[@]}" --input pdfs=1 "$root/books/site.typ" "$out" 2>"$log"; then
  cat "$log" >&2
  exit 1
fi
cat "$log" >&2
if [[ "${STRICT:-}" == 1 ]] && grep '^warning' "$log" | grep -qv 'export is experimental$'; then
  echo "error: the site compiled with warnings (STRICT=1)" >&2
  exit 1
fi
rm -f "$log"

# Each book's PDF, where the site links it: from $PDF_DIR, or built here.
if [[ -n "${PDF_DIR:-}" ]]; then
  for book in "${books[@]}"; do
    cp "$PDF_DIR/$book.pdf" "$out/$book/$book-$version.pdf"
  done
else
  pdfs="$(mktemp -d)"
  OUT_DIR="$pdfs" VERSION="$version" DATE="$date" "$root/scripts/build.sh" >/dev/null
  for book in "${books[@]}"; do
    mv "$pdfs/$book.pdf" "$out/$book/$book-$version.pdf"
  done
  rmdir "$pdfs"
fi

if [[ $mode == serve ]]; then
  exec pagefind --site "$out" --serve
fi
pagefind --site "$out" --quiet
echo "Site: $out/index.html"
