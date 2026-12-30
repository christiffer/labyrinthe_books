# Settings and helpers the PDF, changes and site builds share. Source it after
# setting $root.
#
#   VERSION  edition shown on the cover and the site (default: `git describe`)
#   DATE     date shown with it (default: the current month, e.g. "Dec 2026")
#   SITE_URL where the web site is published (default: the GitHub Pages site)

version="${VERSION:-$(git -C "$root" describe --tags --always --dirty 2>/dev/null || echo 0.0.0)}"
date="${DATE:-$(LC_ALL=C date '+%b %Y')}"
# Where the web site is published, with a slash at the end: a PDF's references to
# other books link there, and so do the rules index's entries.
site_url="${SITE_URL:-https://christiffer.github.io/labyrinthe_books/}"
site_url="${site_url%/}/"
# Fonts the books ship themselves (e.g. Pictswirl for the Calabrim cipher), on
# top of the devbox fonts.
export TYPST_FONT_PATHS="${TYPST_FONT_PATHS:+$TYPST_FONT_PATHS:}$root/books/lib/fonts"

# The books, in the order books/_order.yaml gives them: the order of the web
# site and of a full build. It is a list of groups (#490), each a `group` name
# and its `books`, and must name every book (every books/<book>/main.typ) once,
# so a new or renamed book that isn't in it fails here, loudly.
# (Checked when this file is sourced: `mapfile < <(list_books)` would hide a
# failure inside list_books.)
order_file="$root/books/_order.yaml"
if [[ ! -f "$order_file" ]]; then
  echo "error: books/_order.yaml is missing: it lists the books in order." >&2
  exit 1
fi
# Each entry is a group: a name, unique and not empty, and a list of books,
# not empty either, and nothing else.
if [[ "$(yq -r 'type' "$order_file")" != "!!seq" ]]; then
  echo "error: books/_order.yaml must be a list of groups." >&2
  exit 1
fi
bad_groups="$(yq -r '.[] | select(
    type != "!!map"
    or (keys | sort | join(",")) != "books,group"
    or (.group | type) != "!!str" or .group == ""
    or (.books | type) != "!!seq" or (.books | length) == 0
    or ([.books[] | select(type != "!!str")] | length) > 0
  ) | @json' "$order_file")"
twice_groups="$(yq -r '.[] | select(type == "!!map") | .group // ""' "$order_file" | sort | uniq -d)"
if [[ -n "$bad_groups" || -n "$twice_groups" ]]; then
  {
    echo "error: books/_order.yaml must be a list of groups, each a group name and its books:"
    echo "  - group: Class books"
    echo "    books:"
    echo "      - at-the-sharp-end"
    [[ -n "$bad_groups" ]] && sed 's/^/  not a group: /' <<<"$bad_groups"
    [[ -n "$twice_groups" ]] && sed 's/^/  group named twice: /' <<<"$twice_groups"
  } >&2
  exit 1
fi
mapfile -t ordered_books < <(yq -r '.[].books[]' "$order_file")
book_folders="$(for f in "$root"/books/*/main.typ; do basename "$(dirname "$f")"; done | sort)"
listed_books="$(printf '%s\n' "${ordered_books[@]}" | sort)"
if [[ "$book_folders" != "$listed_books" ]]; then
  {
    echo "error: books/_order.yaml must name every book once."
    comm -23 <(echo "$book_folders") <(echo "$listed_books" | uniq) | sed 's/^/  not listed: /'
    comm -13 <(echo "$book_folders") <(echo "$listed_books" | uniq) | sed 's/^/  no such book: /'
    uniq -d <<<"$listed_books" | sed 's/^/  listed twice: /'
  } >&2
  exit 1
fi
unset order_file bad_groups twice_groups book_folders listed_books

list_books() {
  printf '%s\n' "${ordered_books[@]}"
}

# compile_books <tree> <out> <note> <book>…: compile each
# <tree>/books/<book>/main.typ into <out>/<book>.pdf with the Typst arguments in
# the `typst_args` array, as many books at once as there are processors. Then
# print "==> <book> <note>" and the book's Typst messages, in book order. Fails
# if a book doesn't compile, or with STRICT=1 compiles with warnings.
compile_books() {
  local tree="$1" out="$2" note="$3"
  shift 3
  local logs book max failed=0
  max="$(getconf _NPROCESSORS_ONLN)"
  logs="$(mktemp -d)"
  mkdir -p "$out"
  for book in "$@"; do
    while [[ $(jobs -rp | wc -l) -ge $max ]]; do wait -n; done
    (
      if typst compile "${typst_args[@]}" "$tree/books/$book/main.typ" "$out/$book.pdf" 2>"$logs/$book.log"; then
        echo ok >"$logs/$book.status"
      fi
    ) &
  done
  wait
  for book in "$@"; do
    echo "==> $book $note"
    cat "$logs/$book.log" >&2
    if [[ ! -f "$logs/$book.status" ]]; then
      echo "error: $book failed to compile" >&2
      failed=1
    elif [[ "${STRICT:-}" == 1 ]] && grep -q '^warning' "$logs/$book.log"; then
      echo "error: $book compiled with warnings (STRICT=1)" >&2
      failed=1
    fi
  done
  rm -rf "$logs"
  return "$failed"
}
