#!/usr/bin/env bash
# List the reference targets of a book (books/lib/refs.typ): every slug a
# reference can point at, as "<book>:<slug>". A slug two or more targets share
# is marked "(×n)": it can't be referenced until one of them gets an `id`.
#
#   scripts/targets.sh wizards-grimoire            # every target
#   scripts/targets.sh wizards-grimoire teleport   # targets matching a regex
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
[[ $# -ge 1 ]] || { sed -n '2,/^set -e/p' "$0" | sed '$d; s/^# \{0,1\}//'; exit 2; }
book="$1" filter="${2:-}"
[[ -f "$root/books/$book/main.typ" ]] || { echo "no book: $book" >&2; exit 2; }

typst query --root "$root" --font-path "$root/books/lib/fonts" \
  "$root/books/$book/main.typ" metadata --field value 2>/dev/null |
  python3 -I -c '
import collections, json, re, sys
book, pattern = sys.argv[1], sys.argv[2]
counts = collections.Counter(
    v["anchor"] for v in json.load(sys.stdin) if isinstance(v, dict) and "anchor" in v
)
for slug in sorted(counts):
    if re.search(pattern, slug):
        print(f"{book}:{slug}" + (f"  (×{counts[slug]})" if counts[slug] > 1 else ""))
' "$book" "$filter"
