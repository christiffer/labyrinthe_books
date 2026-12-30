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
#   STRICT=1       fail when a target has no entry, an anchor is no target,
#                  or a link in an entry to the site doesn't resolve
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
# document order with the chapter markers (book-chapter) and the marks of
# shared content (shared-from).
expr='query(metadata).filter(m => type(m.value) == dictionary
  and ("anchor" in m.value or "chapter" in m.value or "shared" in m.value))
  .map(m => (m.value, numbering("1", ..counter(page).at(m.location()))))'
# As many books at once as there are processors (as compile_books does); every
# job is waited for before a failure stops the script.
mkdir -p "$work/queries"
max="$(getconf _NPROCESSORS_ONLN)"
for book in "${books[@]}"; do
  while [[ $(jobs -rp | wc -l) -ge $max ]]; do wait -n || true; done
  (
    typst eval --root "$root" --in "$root/books/$book/main.typ" \
      --input version="$version" --input date="$date" "$expr" \
      >"$work/queries/$book.json" 2>"$work/queries/$book.log" &&
      touch "$work/queries/$book.ok"
  ) &
done
wait
failed=0
for book in "${books[@]}"; do
  if [[ ! -f "$work/queries/$book.ok" ]]; then
    cat "$work/queries/$book.log" >&2
    echo "error: typst eval failed for $book" >&2
    failed=1
  fi
done
[[ $failed == 0 ]] || exit 1

rm -rf "$out"
python3 -I "$root/scripts/rules_index.py" \
  --site "$site" --queries "$work/queries" --out "$out" \
  --books "${books[@]}" --edition "$version" --date "$date" \
  --commit "$(git -C "$root" rev-parse HEAD 2>/dev/null || true)" \
  --site-url "$site_url" --glossary "$root/GLOSSARY.md" \
  ${STRICT:+--strict}

# The source map (#559): each target's source files and fields, and the
# sources themselves, for suggestions. The data files go in as JSON Lines,
# since the script is standard library only.
find "$root/books" -path '*/data/*' -name '*.yaml' ! -name '_*' -print0 |
  xargs -0 -n 300 yq ea -o=json -I0 '{"file": filename, "data": .}' >"$work/data.jsonl"
python3 -I "$root/scripts/source_map.py" --root "$root" --index "$out" --data "$work/data.jsonl"
check-jsonschema --schemafile "$root/scripts/schemas/rules-index-sources.schema.json" \
  "$out/sources.json" >/dev/null

# Every entry against its schema (check-jsonschema reads JSON, not JSON Lines).
python3 -I -c 'import json, sys; json.dump([json.loads(l) for l in open(sys.argv[1])], open(sys.argv[2], "w"))' \
  "$out/entries.jsonl" "$work/entries.json"
schema_url="$(python3 -I -c 'import pathlib, sys; print(pathlib.Path(sys.argv[1]).as_uri())' \
  "$root/scripts/schemas/rules-index-entry.schema.json")"
printf '{"type": "array", "items": {"$ref": "%s"}}' "$schema_url" >"$work/entries.schema.json"
check-jsonschema --schemafile "$work/entries.schema.json" "$work/entries.json" >/dev/null
echo "Rules index: $out"
