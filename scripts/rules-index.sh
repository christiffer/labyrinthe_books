#!/usr/bin/env bash
# Build the rules index (#504) into build/index/: every reference target of
# every book as an entry the chat server answers from (entries.jsonl), with
# the catalogue, the references to each entry and the glossary. See
# docs/architecture/rules_index.md.
#
#   scripts/rules-index.sh            # build the site, then the index
#
# Environment:
#   VERSION, DATE  the edition, as for build.sh
#   SITE_DIR       index a site already built (scripts/site.sh, same tree, same
#                  VERSION and DATE) instead of building one
#   OUT_DIR        where the index goes (default: build/index/)
#   SITE_URL       where the site is published, for the entries' links
#                  (default: the GitHub Pages site)
#   STRICT=1       fail when a target has no entry
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
out="${OUT_DIR:-$root/build/index}"
site_url="${SITE_URL:-https://christiffer.github.io/labyrinthe_books/}"
# shellcheck source=scripts/env.sh
source "$root/scripts/env.sh"
mapfile -t books < <(list_books)

work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

site="${SITE_DIR:-}"
if [[ -z $site ]]; then
  site="$work/site"
  OUT_DIR="$site" VERSION="$version" DATE="$date" "$root/scripts/site.sh" >/dev/null
fi

# Each target's kind and its page in the PDF, from refs.typ's metadata, in
# document order with the chapter markers (book-chapter).
expr='query(metadata).filter(m => type(m.value) == dictionary
  and ("anchor" in m.value or "chapter" in m.value))
  .map(m => (m.value, numbering("1", ..counter(page).at(m.location()))))'
mkdir -p "$work/queries"
pids=()
for book in "${books[@]}"; do
  typst eval --root "$root" --in "$root/books/$book/main.typ" \
    --input version="$version" --input date="$date" "$expr" \
    >"$work/queries/$book.json" &
  pids+=($!)
done
for pid in "${pids[@]}"; do wait "$pid"; done

rm -rf "$out"
python3 -I "$root/scripts/rules_index.py" \
  --site "$site" --queries "$work/queries" --out "$out" \
  --books "${books[@]}" --edition "$version" --date "$date" \
  --commit "$(git -C "$root" rev-parse HEAD 2>/dev/null || true)" \
  --site-url "$site_url" --glossary "$root/GLOSSARY.md" \
  ${STRICT:+--strict}

# Every entry against its schema (check-jsonschema reads JSON, not JSON Lines).
python3 -I -c 'import json, sys; json.dump([json.loads(l) for l in open(sys.argv[1])], open(sys.argv[2], "w"))' \
  "$out/entries.jsonl" "$work/entries.json"
printf '{"type": "array", "items": {"$ref": "file://%s/scripts/schemas/rules-index-entry.schema.json"}}' \
  "$root" >"$work/entries.schema.json"
check-jsonschema --schemafile "$work/entries.schema.json" "$work/entries.json" >/dev/null
echo "Rules index: $out"
