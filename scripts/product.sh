#!/usr/bin/env bash
# Check the product architecture pages (docs/product/) and write their
# generated parts.
#
#   scripts/product.sh          # check, then rewrite the generated parts
#   scripts/product.sh --check  # check, and report pages whose generated parts
#                               # are out of date (exit 1); CI runs this
#
# Each page starts with YAML front matter (fqn, title, status, uses,
# depends_on), validated against docs/product/page.schema.json. A person writes
# the front matter and the Overview, User stories and Business rules sections
# (and any other section, such as the root page's "How to read these pages").
# scripts/product.py writes the rest from the front matter of every page: the
# title, the Status/Parent/Sub-features table, the Uses, Depends on and Used by
# links and the root page's feature tree. It also checks that each fqn matches
# its page's path, that every feature named exists, that Depends on has no
# cycle, that user stories and business rules follow the house form, and that
# planned work relies only on what exists or comes in an earlier milestone.
#
# The pre-commit hook runs this script, and CI fails if a page is stale.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
check=()
[[ "${1:-}" == --check ]] && check=(--check)

for tool in yq check-jsonschema; do
  if ! command -v "$tool" >/dev/null; then
    # Outside the devbox environment (e.g. the git hook run from an editor).
    if [[ -z "${DEVBOX_SHELL_ENABLED:-}" ]] && command -v devbox >/dev/null; then
      exec devbox run -q -- "$0" "$@"
    fi
    echo "$tool not found. Run this through devbox: devbox run product" >&2
    exit 1
  fi
done

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

# Each page's front matter as JSON, named after the page's path
# (docs/product/site/search.md -> docs__product__site__search.md.json), so
# the schema check's messages name the page.
cd "$root"
status=0
while IFS= read -r -d '' page; do
  if [[ "$(head -n1 "$page")" != --- ]]; then
    echo "$page: no front matter: start the page with a --- block (see docs/product/page.schema.json)" >&2
    status=1
    continue
  fi
  if ! yq --front-matter=extract -o json '.' "$page" >"$tmp/${page//\//__}.json"; then
    echo "$page: the front matter isn't valid YAML" >&2
    status=1
  fi
done < <(find docs/product -name '*.md' -print0)
[[ $status -eq 0 ]] || exit 1

(cd "$tmp" && check-jsonschema --schemafile "$root/docs/product/page.schema.json" ./*.json)
python3 -I scripts/product.py "${check[@]}" "$root" "$tmp"
