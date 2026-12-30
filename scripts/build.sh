#!/usr/bin/env bash
# Build the rulebooks into build/<book>.pdf. Every books/<book>/main.typ is a book.
#
#   scripts/build.sh                           # build every book
#   scripts/build.sh evolution-classes         # build the named books
#   scripts/build.sh --watch evolution-classes # rebuild one book on every change
#
# Environment:
#   VERSION  edition printed on the cover (default: `git describe`)
#   DATE     date printed on the cover (default: the current month, e.g. "Dec 2026")
#   SITE_URL the web site that references to other books link to (default: the
#            GitHub Pages site)
#   OUT_DIR  where the PDFs go (default: build/)
#   STRICT=1 treat Typst warnings (e.g. a missing font) as errors
#
# Books compile several at once (one per processor). Each book's messages are
# printed under its name, in order, once they have all finished.
#
# Typst runs with the repository as its root, so `/books/lib/...` imports work
# from any file. Run it through devbox (`devbox run build`). That gives you the
# pinned typst and the bundled fonts, and keeps fonts installed on your machine
# out of the PDF.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
out="${OUT_DIR:-$root/build}"
# shellcheck source=scripts/env.sh
source "$root/scripts/env.sh"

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

typst_args=(--root "$root" --input version="$version" --input date="$date" --input site-url="$site_url")

for book in "${books[@]}"; do
  if [[ ! -f "$root/books/$book/main.typ" ]]; then
    echo "No such book: $book (one of: $(list_books | tr '\n' ' '))" >&2
    exit 1
  fi
done

mkdir -p "$out"
if [[ "$mode" == watch ]]; then
  echo "==> ${books[0]} ($version, $date)"
  exec typst watch "${typst_args[@]}" "$root/books/${books[0]}/main.typ" "$out/${books[0]}.pdf"
fi

# Several books at once (compile_books in env.sh).
compile_books "$root" "$out" "($version, $date)" "${books[@]}"
