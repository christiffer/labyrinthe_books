#!/usr/bin/env bash
# One-off: convert every books/*/data/**/*.json file to YAML next to it, then
# delete the JSON. Not kept after the migration (#12).
#
#   devbox run -- scripts/json-to-yaml.sh
#
# What it changes besides the format:
# - Objects keyed "1", "2", … become lists, in numeric order (JSON sorted them
#   as strings: 1, 10, 11, 2, …). Objects of objects become lists of objects
#   with the key as a "level" field ("rank" under a *ranks key). Contiguous
#   scalars from 1 become a plain list (costs: [20, 60, …]).
# - "desc" is renamed "description", as everywhere else.
# - Null fields are dropped.
# - cost / table / max that are plain numbers in a string become numbers.
# - Keys are ordered for reading: name-like fields first, prose and nested
#   lists last (JSON sorted them alphabetically).
# - In prose fields of files that render today (prose_re below), a single
#   newline was a line break. Markdown would join it into one line, so it gets
#   a "\" hard break. Literal backslashes, and lines that Markdown would read
#   as a list item, heading or quote, are escaped with a backslash.
# - Long or multi-line strings are written as "|-" block scalars.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

# Files whose prose is rendered today, so must keep rendering the same.
prose_re='^books/evolution-classes/data/|^books/evolution-races/data/races/(alfar|elysians|halflings|silver_folk|tribals/ogres)\.json$'

# shellcheck disable=SC2016
jq_prog='
def numdict: type == "object" and length > 0 and (keys | all(test("^[0-9]+$")));

def first_keys: ["title", "name", "class", "level", "rank", "index", "available",
  "life", "cost", "costs", "table", "max", "path_cost", "prerequisite"];
def last_keys: ["description", "restrictions", "abilities", "levels", "versions",
  "ranks", "options", "entries", "notes", "post_6th"];
def ordered:
  . as $o | (keys_unsorted) as $k
  | ([first_keys[] | select(. as $x | $k | index($x))]) as $f
  | ([last_keys[] | select(. as $x | $k | index($x))]) as $l
  | ($f + [$k[] | select(. as $x | ($f + $l) | index($x) | not)] + $l)
  | reduce .[] as $key ({}; . + {($key): $o[$key]});

# Markdown escapes for text that rendered literally before.
def md:
  if $prose then
    gsub("\\\\"; "\\\\")
    | gsub("(?<![\n])\n(?![\n])"; "\\\n")
    | gsub("(?<s>^|\n)(?<m>[-+*#>]|[0-9]+[.)])(?<e> |$)"; "\(.s)\\\(.m)\(.e)")
  else . end;

def conv(parent):
  if numdict then
    (to_entries | sort_by(.key | tonumber)) as $e
    | (if (parent | test("ranks$")) then "rank" else "level" end) as $name
    | if ($e | all(.value | type == "object")) then
        $e | map({($name): (.key | tonumber)} + (.value | conv("")) | ordered)
      elif ($e | map(.key | tonumber)) == [range(1; ($e | length) + 1)] then
        $e | map(.value | conv(""))
      else
        $e | map({($name): (.key | tonumber), description: (.value | conv("description"))})
      end
  elif type == "object" then
    with_entries(select(.value != null))
    | with_entries(
      .key |= (if . == "desc" then "description" else . end)
      | .key as $k
      | .value |= (conv($k)
          | if ($k | IN("cost", "table", "max")) and type == "string" and test("^[0-9]+$")
            then tonumber else . end))
    | ordered
  elif type == "array" then map(conv(parent))
  elif type == "string" and (parent | IN("description", "notes", "restrictions")) then md
  else . end;

conv("")
'

# yq: block scalars for long or multi-line strings; everything else is left to
# yq, which quotes only what YAML would otherwise read as another type.
yq_prog='(.. | select(tag == "!!str" and ((test("\n")) or (length > 80)))) style="literal" | (.. | select(tag == "!!seq" and length > 0 and all_c(tag == "!!int"))) style="flow"'

# The schema (books/lib/schemas/<name>.schema.json) for the data that books
# render today. The rest of the races data gets schemas in #8.
schema_for() {
  case "$1" in
    books/*/data/multiclass_options/*) echo class ;;
    books/evolution-classes/data/tables/*) echo ability-table ;;
    books/evolution-classes/data/costs/*) echo cost-table ;;
    books/evolution-races/data/races/alfar.json | books/evolution-races/data/races/elysians.json | \
      books/evolution-races/data/races/halflings.json | books/evolution-races/data/races/silver_folk.json | \
      books/evolution-races/data/races/tribals/ogres.json) echo level-table ;;
  esac
}

cd "$root"
while IFS= read -r -d '' json; do
  rel="${json#./}"
  prose=false
  [[ "$rel" =~ $prose_re ]] && prose=true
  yaml="${rel%.json}.yaml"
  schema="$(schema_for "$rel")"
  {
    if [[ -n "$schema" ]]; then
      echo "# yaml-language-server: \$schema=$(realpath -m --relative-to="$(dirname "$rel")" "books/lib/schemas/$schema.schema.json")"
    fi
    jq --argjson prose "$prose" "$jq_prog" "$rel" | yq -p json -o yaml "$yq_prog"
  } >"$yaml"
  rm "$rel"
done < <(find books -path '*/data/*' -name '*.json' -print0 | sort -z)
