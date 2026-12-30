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
# Both sides are built with the same fixed cover edition, date and creation
# timestamp, so a page only counts as changed when its rendered pixels differ.
#
# To compare PDFs already built from the working tree instead of building it
# again (CI reuses those of `devbox run check`), name their folder in HEAD_DIR
# and set VERSION, DATE and SOURCE_DATE_EPOCH to what they were built with. The
# base is built with the same. The folder must hold every book's PDF and no
# others, as build.sh leaves build/:
#   HEAD_DIR=build VERSION=… DATE=… SOURCE_DATE_EPOCH=… scripts/compare.sh
#
# A book whose PDF is byte-identical on both sides isn't rendered at all, and
# the rest are rendered in parallel. Output goes to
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

# SOURCE_DATE_EPOCH fixes the PDF's creation date, which makes the build
# reproducible: an unchanged book gives a byte-identical PDF.
if [[ -n "${HEAD_DIR:-}" ]]; then
  for var in VERSION DATE SOURCE_DATE_EPOCH; do
    if [[ -z "${!var:-}" ]]; then
      echo "HEAD_DIR needs the $var its PDFs were built with." >&2
      exit 2
    fi
  done
  export VERSION DATE SOURCE_DATE_EPOCH
  head="$(cd "$HEAD_DIR" && pwd)"
else
  export VERSION=compare DATE=compare SOURCE_DATE_EPOCH=0
  head="$work/head"
fi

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
if [[ -n "${HEAD_DIR:-}" ]]; then
  echo "Head: the PDFs in $HEAD_DIR"
else
  echo "Building head (working tree)…"
  OUT_DIR="$head" "$root/scripts/build.sh" >/dev/null
fi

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
export -f page_hashes
export dpi

pdf_pages() { pdfinfo "$1" | awk '/^Pages:/ { print $2 }'; }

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
mapfile -t books < <(ls "$work/base" "$head" | grep '\.pdf$' | sed 's/\.pdf$//' | sort -u)

# Render the books that differ, every book and side at once.
jobs=()
for book in "${books[@]}"; do
  b="$work/base/$book.pdf" h="$head/$book.pdf"
  if [[ -f "$b" && -f "$h" ]] && ! cmp -s "$b" "$h"; then
    jobs+=("$b" "$work/png/$book/base" "$work/$book.base" "$h" "$work/png/$book/head" "$work/$book.head")
  fi
done
if [[ ${#jobs[@]} -gt 0 ]]; then
  printf '%s\0' "${jobs[@]}" |
    xargs -0 -n 3 -P "$(getconf _NPROCESSORS_ONLN)" bash -c 'page_hashes "$1" "$2" >"$3"' _
fi

for book in "${books[@]}"; do
  b="$work/base/$book.pdf" h="$head/$book.pdf"
  if [[ ! -f "$b" ]]; then
    echo "| $book | new book | – |" >>"$summary"
    echo "$book" >>"$out/changed.txt"
    continue
  fi
  if [[ ! -f "$h" ]]; then echo "| $book | removed | – |" >>"$summary"; continue; fi
  if cmp -s "$b" "$h"; then
    echo "| $book | $(pdf_pages "$b") | none |" >>"$summary"
    continue
  fi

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
