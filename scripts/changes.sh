#!/usr/bin/env bash
# Build each book with its changes since a base version highlighted: added text
# in blue, removed text struck through in blue, a blue bar in the margin beside
# each change and a list of the changed pages after the cover. For readers who
# want to see what changed without reading git logs (#24).
#
#   scripts/changes.sh [base-ref] [book…]   # default base: the latest release tag
#
# Output: build/changes/<book>.pdf (OUT_DIR to change it). A book that doesn't
# exist in the base is skipped. VERSION, DATE and STRICT work as in build.sh.
#
# Only rules text is compared: the data files, text/*.md and the prose lines of
# chapters/*.typ. Changes to Typst code, layout or the book's structure aren't
# marked. See scripts/changes.py for how the marking works.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
out="${OUT_DIR:-$root/build/changes}"
# shellcheck source=scripts/env.sh
source "$root/scripts/env.sh"

latest_release() {
  git -C "$root" describe --tags --abbrev=0 --match 'v[0-9][0-9].[0-9][0-9].*' "${1:-HEAD}" 2>/dev/null
}

base_ref="${1:-$(latest_release || true)}"
[[ $# -gt 0 ]] && shift
if [[ -z "$base_ref" ]]; then
  echo "No release tag to compare with: pass a base ref (scripts/changes.sh <ref>)." >&2
  exit 2
fi
# The name readers see: the tag, or the ref and its commit.
if git -C "$root" rev-parse -q --verify "refs/tags/$base_ref" >/dev/null; then
  label="$base_ref"
else
  label="$base_ref ($(git -C "$root" rev-parse --short "$base_ref"))"
fi

if [[ $# -gt 0 ]]; then
  books=("$@")
else
  mapfile -t books < <(list_books)
fi

work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

echo "Marking changes since $label…"
mkdir -p "$work/base"
git -C "$root" archive "$base_ref" books | tar -x -C "$work/base"
python3 "$root/scripts/changes.py" "$work/base/books" "$root/books" "$work/tree/books"

args=(--root "$work/tree" --input version="$version" --input date="$date" --input changes="$label")
mkdir -p "$out"
for book in "${books[@]}"; do
  if [[ ! -f "$work/tree/books/$book/main.typ" ]]; then
    echo "No such book: $book (one of: $(list_books | tr '\n' ' '))" >&2
    exit 1
  fi
  if [[ ! -d "$work/base/books/$book" ]]; then
    echo "==> $book: not in $label, skipped"
    continue
  fi
  echo "==> $book (changes since $label)"
  log="$work/typst.log"
  if ! typst compile "${args[@]}" "$work/tree/books/$book/main.typ" "$out/$book.pdf" 2>"$log"; then
    cat "$log" >&2
    exit 1
  fi
  cat "$log" >&2
  if [[ "${STRICT:-}" == 1 ]] && grep -q '^warning' "$log"; then
    echo "error: $book compiled with warnings (STRICT=1)" >&2
    exit 1
  fi
done
