# Settings the PDF and site builds share. Source it after setting $root.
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
