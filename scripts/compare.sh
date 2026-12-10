#!/usr/bin/env bash
# Compare the PDFs built from the working tree with those built from a base git
# ref, one rendered page at a time.
#
#   scripts/compare.sh [base-ref]    # default base: origin/main
#
# If books were renamed since the base, map the old names to the new ones so the
# PDFs are paired up:
#   RENAMED="classes=evolution-classes races=evolution-races" scripts/compare.sh
#
# Both sides are built with the same fixed cover edition and date, so a page
# only counts as changed when its rendered pixels differ. Output goes to
# build/compare/:
#   summary.md                   a Markdown table per book (also appended to
#                                $GITHUB_STEP_SUMMARY when running in CI)
#   changed.txt                  the books with changed pages, and new books,
#                                one per line (CI links their PDFs on the PR)
#   <book>/NNNN-{base,head}.png  base and head images of the changed pages
#                                (the first 40 per book)
# This only reports. It always exits 0 unless a build fails.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
base_ref="${1:-origin/main}"
out="$root/build/compare"
max_images=40
dpi=60

work="$(mktemp -d)"
cleanup() {
  git -C "$root" worktree remove --force "$work/base-src" >/dev/null 2>&1 || true
  rm -rf "$work"
}
trap cleanup EXIT

export VERSION=compare DATE=compare

base_sha="$(git -C "$root" rev-parse --short "$base_ref")"
git -C "$root" worktree add --detach --quiet "$work/base-src" "$base_ref"
if [[ ! -x "$work/base-src/scripts/build.sh" ]]; then
  echo "Base $base_ref has no scripts/build.sh, so there is nothing to compare against." >&2
  exit 1
fi

echo "Building base ($base_ref @ $base_sha)…"
OUT_DIR="$work/base" "$work/base-src/scripts/build.sh" >/dev/null
# Older build scripts ignore OUT_DIR and write to build/ in their own tree.
[[ -d "$work/base" ]] || mv "$work/base-src/build" "$work/base"
for pair in ${RENAMED:-}; do
  old="${pair%%=*}" new="${pair#*=}"
  [[ -f "$work/base/$old.pdf" ]] && mv "$work/base/$old.pdf" "$work/base/$new.pdf"
done
echo "Building head (working tree)…"
OUT_DIR="$work/head" "$root/scripts/build.sh" >/dev/null

# Render each page to PNG and record "<page number> <sha256>" per line.
page_hashes() { # <pdf> <png-dir>
  mkdir -p "$2"
  pdftoppm -r "$dpi" -png "$1" "$2/p"
  for f in "$2"/p-*.png; do
    n="${f##*-}"; n="$((10#${n%.png}))"
    mv "$f" "$2/$(printf '%04d' "$n").png"
  done
  (cd "$2" && sha256sum -- *.png | awk '{ sub(/\.png$/, "", $2); print $2+0, $1 }')
}

# "1 2 3 7 9 10" -> "1–3, 7, 9–10"
ranges() {
  awk '{
    for (i = 1; i <= NF; i++) {
      if (i == 1) { s = p = $i; continue }
      if ($i == p + 1) { p = $i; continue }
      out = out (out ? ", " : "") (s == p ? s : s "–" p); s = p = $i
    }
    if (NF) out = out (out ? ", " : "") (s == p ? s : s "–" p)
    print out
  }'
}

rm -rf "$out"
mkdir -p "$out"
: >"$out/changed.txt"
summary="$out/summary.md"
{
  echo "### PDF comparison against \`$base_ref\` ($base_sha)"
  echo
  echo "| Book | Pages (base → head) | Changed pages |"
  echo "|---|---|---|"
} >"$summary"

total_changed=0
mapfile -t books < <(ls "$work/base" "$work/head" | grep '\.pdf$' | sed 's/\.pdf$//' | sort -u)
for book in "${books[@]}"; do
  b="$work/base/$book.pdf" h="$work/head/$book.pdf"
  if [[ ! -f "$b" ]]; then
    echo "| $book | new book | – |" >>"$summary"
    echo "$book" >>"$out/changed.txt"
    continue
  fi
  if [[ ! -f "$h" ]]; then echo "| $book | removed | – |" >>"$summary"; continue; fi

  page_hashes "$b" "$work/png/$book/base" >"$work/$book.base"
  page_hashes "$h" "$work/png/$book/head" >"$work/$book.head"
  nb=$(wc -l <"$work/$book.base") nh=$(wc -l <"$work/$book.head")

  # A page is changed if it exists on only one side or its hashes differ.
  changed=$(join -a1 -a2 -e missing -o 0,1.2,2.2 \
    <(sort -k1,1 "$work/$book.base") <(sort -k1,1 "$work/$book.head") |
    awk '$2 != $3 { print $1 }' | sort -n | tr '\n' ' ')
  count=$(wc -w <<<"$changed")
  total_changed=$((total_changed + count))

  if [[ $count -eq 0 ]]; then
    list="none"
  else
    list="$count: $(ranges <<<"$changed")"
    echo "$book" >>"$out/changed.txt"
    mkdir -p "$out/$book"
    for n in $(tr ' ' '\n' <<<"$changed" | head -n "$max_images"); do
      p="$(printf '%04d' "$n")"
      [[ -f "$work/png/$book/base/$p.png" ]] && cp "$work/png/$book/base/$p.png" "$out/$book/$p-base.png"
      [[ -f "$work/png/$book/head/$p.png" ]] && cp "$work/png/$book/head/$p.png" "$out/$book/$p-head.png"
    done
  fi
  pages="$nb → $nh"; [[ $nb -eq $nh ]] && pages="$nb"
  echo "| $book | $pages | $list |" >>"$summary"
done

{
  echo
  if [[ $total_changed -eq 0 ]]; then
    echo "No rendered changes."
  else
    echo "$total_changed changed page(s). Images of the changed pages are in \`build/compare/\` (the CI artifact \`pdf-compare\`)."
    echo "An inserted or removed page shifts every page after it, so look at the first changed page."
  fi
} >>"$summary"

cat "$summary"
if [[ -n "${GITHUB_STEP_SUMMARY:-}" ]]; then cat "$summary" >>"$GITHUB_STEP_SUMMARY"; fi
