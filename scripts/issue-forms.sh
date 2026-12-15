#!/usr/bin/env bash
# Write the Book dropdown of the issue forms (.github/ISSUE_TEMPLATE/*.yml,
# #560): every book folder, in the order of books/_order.yaml. label.yml turns
# the one chosen into a "book: <book>" label. The pre-commit hook runs this
# script, so a book added to books/_order.yaml reaches the forms.
#
#   scripts/issue-forms.sh          # (re)write the options
#   scripts/issue-forms.sh --check  # only report forms that are out of date (exit 1)
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
check=0
[[ "${1:-}" == --check ]] && check=1

if ! command -v yq >/dev/null; then
  if [[ -z "${DEVBOX_SHELL_ENABLED:-}" ]] && command -v devbox >/dev/null; then
    exec devbox run -q -- "$0" "$@"
  fi
  echo "yq not found. Run this through devbox." >&2
  exit 1
fi

books="$(yq -o=json -I=0 '[.[].books[]]' "$root/books/_order.yaml")"
status=0
for form in "$root"/.github/ISSUE_TEMPLATE/*.yml; do
  [[ "$(yq '[.body[] | select(.id == "book")] | length' "$form" 2>/dev/null)" == 1 ]] || continue
  current="$(yq -o=json -I=0 '.body[] | select(.id == "book") | .attributes.options' "$form")"
  [[ "$current" == "$books" ]] && continue
  if ((check)); then
    echo "Out of date: ${form#"$root"/} (its Book options aren't the books of books/_order.yaml; run scripts/issue-forms.sh)" >&2
    status=1
  else
    BOOKS="$books" yq -i '(.body[] | select(.id == "book") | .attributes.options) = (env(BOOKS) | .. style="")' "$form"
    echo "Updated ${form#"$root"/}"
  fi
done
exit "$status"
