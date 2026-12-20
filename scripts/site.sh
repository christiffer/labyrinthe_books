#!/usr/bin/env bash
# Build the web site into build/site/: every book as HTML pages (books/site.typ,
# Typst's bundle export), each book's PDF, and a Pagefind search index.
#
#   scripts/site.sh           # build the site
#   scripts/site.sh --serve   # build it and serve it at http://localhost:1414
#   scripts/site.sh --watch   # rebuild the pages on every change and serve them
#                             # with live reload (http://localhost:3000). Only
#                             # the pages: no search or PDFs.
#   scripts/site.sh --chat-check  # only check that the chat page (chat.html)
#                             # and the "Suggest an edit" links build: the
#                             # pages of the first book alone, with $CHAT_URL
#                             # and $SUGGEST_URL or dummy addresses, into a
#                             # temporary folder that is then removed. `devbox
#                             # run check` runs it, as CI's site has neither.
#
# Environment:
#   VERSION, DATE  the edition, as for build.sh
#   OUT_DIR        where the site goes (default: build/site/)
#   PDF_DIR        take the books' PDFs from <PDF_DIR>/<book>.pdf instead of
#                  building them. They must be built from the same tree with
#                  the same VERSION and DATE (`devbox run check` does this).
#   CHAT_URL       the chat server's address (Rules in chat): adds chat.html,
#                  which says how to connect a chat assistant to the books
#   SUGGEST_URL    the suggest page's address (Suggestions, #564): adds a
#                  "Suggest an edit" link to every entry and heading
#   STRICT=1       fail on Typst warnings, except the "export is experimental"
#                  ones. A "was ignored during HTML export" warning means a
#                  page lost content.
#
# The covers and fonts are shrunk for the web (#172): each raster cover becomes
# WebP copies $cover_widths pixels wide (cwebp), and each font WOFF2
# (woff2_compress). --watch serves the originals.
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
  --chat-check) mode=chat-check ;;
  "") ;;
  *) echo "usage: $0 [--serve | --watch | --chat-check]" >&2; exit 2 ;;
esac

mapfile -t books < <(list_books)
if [[ $mode == chat-check ]]; then
  books=("${books[0]}")
  CHAT_URL="${CHAT_URL:-https://chat.invalid/mcp}"
  SUGGEST_URL="${SUGGEST_URL:-https://chat.invalid/contribute/suggest}"
  out="$(mktemp -d)"
fi
# The covers' WebP widths: the landing page shows a cover about 14rem wide, a
# book's page at most 28rem; 900 covers that at twice the pixel density.
cover_widths=300,600,900
args=(
  --root "$root" --features html,bundle --format bundle
  --input books="$(IFS=,; echo "${books[*]}")"
  --input version="$version" --input date="$date"
)
# Rules in chat (#509): the chat server's address gives the site its connect page.
[[ -n "${CHAT_URL:-}" ]] && args+=(--input chat-url="$CHAT_URL")
# Suggestions (#564): the suggest page's address gives every target a link.
[[ -n "${SUGGEST_URL:-}" ]] && args+=(--input suggest-url="$SUGGEST_URL")

echo "==> site ($version, $date): ${books[*]}${CHAT_URL:+ (chat page: $CHAT_URL)}"
rm -rf "$out"
mkdir -p "$out"

if [[ $mode == watch ]]; then
  exec typst watch "${args[@]}" "$root/books/site.typ" "$out"
fi

log="$(mktemp)"
trap 'rm -f "$log"' EXIT
if ! typst compile "${args[@]}" --input pdfs=1 \
  --input cover-widths="$cover_widths" --input woff2=1 \
  "$root/books/site.typ" "$out" 2>"$log"; then
  cat "$log" >&2
  exit 1
fi
cat "$log" >&2
if [[ "${STRICT:-}" == 1 ]] && grep '^warning' "$log" | grep -qv 'export is experimental$'; then
  echo "error: the site compiled with warnings (STRICT=1)" >&2
  exit 1
fi
rm -f "$log"
if [[ $mode == chat-check ]]; then
  ok=0
  [[ -s "$out/chat.html" ]] && ok=1
  links=1
  grep -rqF "class=\"suggest\" href=\"$SUGGEST_URL?ref=" "$out" || links=0
  # The connect page's contributor section (#563): the contribute mode's MCP address.
  contribute=1
  grep -qF "${SUGGEST_URL%/contribute/suggest}/contribute/mcp" "$out/chat.html" 2>/dev/null || contribute=0
  rm -rf "$out"
  if [[ $ok == 0 ]]; then
    echo "error: the site built without chat.html" >&2
    exit 1
  fi
  if [[ $contribute == 0 ]]; then
    echo "error: chat.html has no contributor address" >&2
    exit 1
  fi
  if [[ $links == 0 ]]; then
    echo "error: the site built without \"Suggest an edit\" links" >&2
    exit 1
  fi
  echo "Chat page and suggest links: OK"
  exit 0
fi

# The web copies of the covers and fonts, in place of the originals.
shopt -s nullglob
for cover in "$out"/*/cover.{jpeg,jpg,png}; do
  for w in ${cover_widths//,/ }; do
    cwebp -quiet -mt -q 80 -resize "$w" 0 "$cover" -o "${cover%/*}/cover-$w.webp"
  done
  rm "$cover"
done
for font in "$out"/fonts/*.ttf; do
  woff2_compress "$font" >/dev/null 2>&1
  rm "$font"
done
shopt -u nullglob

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
