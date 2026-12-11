# Settings and helpers the PDF, changes and site builds share. Source it after
# setting $root.
#
#   VERSION  edition shown on the cover and the site (default: `git describe`)
#   DATE     date shown with it (default: the current month, e.g. "Dec 2026")

version="${VERSION:-$(git -C "$root" describe --tags --always --dirty 2>/dev/null || echo 0.0.0)}"
date="${DATE:-$(LC_ALL=C date '+%b %Y')}"
# Fonts the books ship themselves (e.g. Pictswirl for the Calabrim cipher), on
# top of the devbox fonts.
export TYPST_FONT_PATHS="${TYPST_FONT_PATHS:+$TYPST_FONT_PATHS:}$root/books/lib/fonts"

list_books() {
  for f in "$root"/books/*/main.typ; do basename "$(dirname "$f")"; done | sort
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
