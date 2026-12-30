#!/usr/bin/env bash
# Check each class's "at 8th level" section against its by-level tables (#600).
#
#   scripts/check-at-8th.sh
#
# A standard class's data file holds both: `at_8th`, written by hand and
# printed on the class's page, and the tables marked `by_level`, which
# Evolution (Classes) prints. scripts/check_at_8th.py compares them (life,
# dexterity AC, power and skill levels), so a change to one that the other
# misses fails the pre-commit hook and CI.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

if ! command -v yq >/dev/null; then
  # Outside the devbox environment (e.g. the git hook run from an editor).
  if [[ -z "${DEVBOX_SHELL_ENABLED:-}" ]] && command -v devbox >/dev/null; then
    exec devbox run -q -- "$0" "$@"
  fi
  echo "yq not found. Run this through devbox: devbox run -- $0" >&2
  exit 1
fi

cd "$root"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

# Each class file as JSON, named after its path.
while IFS= read -r file; do
  yq -o json '.' "$file" >"$tmp/${file//\//__}.json"
done < <(grep -rl --include='*.yaml' '^at_8th:' books || true)
python3 -I scripts/check_at_8th.py "$tmp"
