#!/usr/bin/env bash
# Validate every data file that declares a schema against it.
#
#   scripts/check-schemas.sh
#
# A data file declares its schema on its first line, which also gives editors
# with the YAML language server (VS Code, Neovim, Zed, …) autocomplete:
#   # yaml-language-server: $schema=../../../lib/schemas/class.schema.json
# Each book's book.yaml is checked the same way. Files without that line aren't checked (data that has no schema yet, #8), so
# copy it into new files.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if ! command -v check-jsonschema >/dev/null; then
  # Outside the devbox environment (e.g. the git hook run from an editor).
  if [[ -z "${DEVBOX_SHELL_ENABLED:-}" ]] && command -v devbox >/dev/null; then
    exec devbox run -q -- "$0" "$@"
  fi
  echo "check-jsonschema not found. Run this through devbox: devbox run -- $0" >&2
  exit 1
fi

cd "$root"
status=0
declare -A files_by_schema=() normalised=()
# One awk reads every file's first line ("<file><TAB><line>"): a process or
# two per file is most of the run time with thousands of files.
while IFS=$'\t' read -r file line; do
  [[ "$line" =~ ^#\ yaml-language-server:\ \$schema=(.+)$ ]] || continue
  # Normalise the path (without GNU-only realpath flags) so files that name
  # the same schema are checked together. Files in one folder name the same
  # path, so each is normalised once.
  schema="${file%/*}/${BASH_REMATCH[1]}"
  if [[ -z "${normalised[$schema]+set}" ]]; then
    if [[ -f "$schema" ]]; then
      path="$(cd "${schema%/*}" && pwd)/${schema##*/}"
      normalised["$schema"]="${path#"$root"/}"
    else
      normalised["$schema"]=""
    fi
  fi
  if [[ -n "${normalised[$schema]}" ]]; then
    files_by_schema["${normalised[$schema]}"]+="$file"$'\n'
  else
    echo "$file: no such schema: $schema" >&2
    status=1
  fi
done < <(find books \( -path "*/data/*" -o -path "books/*/book.yaml" \) \( -name "*.yaml" -o -name "*.yml" \) ! -name "_*" -print0 |
  sort -z | xargs -0 awk 'FNR == 1 { print FILENAME "\t" $0; nextfile }')

for schema in "${!files_by_schema[@]}"; do
  mapfile -t files < <(printf '%s' "${files_by_schema[$schema]}")
  check-jsonschema --schemafile "$schema" "${files[@]}" || status=1
done
exit "$status"
