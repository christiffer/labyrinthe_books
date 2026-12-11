# Settings the PDF and site builds share. Source it after setting $root.
#
#   VERSION  edition shown on the cover and the site (default: `git describe`)
#   DATE     date shown with it (default: the current month, e.g. "Dec 2026")

version="${VERSION:-$(git -C "$root" describe --tags --always --dirty 2>/dev/null || echo 0.0.0)}"
date="${DATE:-$(LC_ALL=C date '+%b %Y')}"
# Fonts the books ship themselves (e.g. Pictswirl for the Calabrim cipher), on
# top of the devbox fonts.
export TYPST_FONT_PATHS="${TYPST_FONT_PATHS:+$TYPST_FONT_PATHS:}$root/books/lib/fonts"

# The books, in the order books/_order.yaml gives them: the order of the web
# site and of a full build. It must name every book (every books/<book>/main.typ)
# once, so a new or renamed book that isn't in it fails here, loudly.
# (Checked when this file is sourced: `mapfile < <(list_books)` would hide a
# failure inside list_books.)
order_file="$root/books/_order.yaml"
if [[ ! -f "$order_file" ]]; then
  echo "error: books/_order.yaml is missing: it lists the books in order." >&2
  exit 1
fi
mapfile -t ordered_books < <(yq -r '.[]' "$order_file")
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
unset order_file book_folders listed_books

list_books() {
  printf '%s\n' "${ordered_books[@]}"
}
