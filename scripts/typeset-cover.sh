#!/usr/bin/env bash
# Render a book's typeset cover, books/<book>/assets/cover.typ, to
# books/<book>/assets/cover.svg, for a source with no cover art whose title
# page is too coarse a scan to use (The Land of the Seven Winds). Give the
# book `cover: assets/cover.svg` in book.yaml. The SVG holds the glyphs as
# outlines, so the cover doesn't need its fonts to build; run this again after
# changing cover.typ.
#
#   scripts/typeset-cover.sh land-of-the-seven-winds
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# shellcheck source=env.sh
source "$root/scripts/env.sh"
book="${1:?usage: scripts/typeset-cover.sh <book>}"
dir="$root/books/$book/assets"
typst compile --root "$root" "$dir/cover.typ" "$dir/cover.svg"
# As the pre-commit hooks want it: no trailing spaces, a final newline.
sed -i -e 's/[[:space:]]*$//' -e '$a\' "$dir/cover.svg"
echo "Wrote books/$book/assets/cover.svg"
