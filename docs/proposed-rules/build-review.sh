#!/usr/bin/env bash
# Compile the unapproved review register, separately from published books.
# Run from the repository: devbox run -- bash docs/proposed-rules/build-review.sh
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$root"
export TYPST_FONT_PATHS="${TYPST_FONT_PATHS:+$TYPST_FONT_PATHS:}$root/books/lib/fonts"
mkdir -p build/review
python3 -I docs/proposed-rules/render-data.py \
  docs/proposed-rules/Labyrinthe-New-Rules.md build/review/data.json
log="$(mktemp)"
trap 'rm -f "$log"' EXIT
if ! typst compile --root "$root" docs/proposed-rules/main.typ \
  build/review/new-rules-draft.pdf 2>"$log"; then
  cat "$log" >&2
  exit 1
fi
cat "$log" >&2
if grep -q '^warning' "$log"; then
  echo "Review book compiled with warnings" >&2
  exit 1
fi
