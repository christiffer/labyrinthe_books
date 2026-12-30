#!/usr/bin/env bash
# Make the original edition: every book as it was first transcribed from its
# source rulebook, with today's layout, site and tools. It is the last edition
# the Club's rules were signed off in, so it is the latest full release until
# the changes since are signed off, and what they are highlighted against.
#
#   scripts/original.sh [branch]     # default: original-edition
#
# Commits it to a new local branch and leaves your working tree alone. It
# doesn't tag, push or release anything: it prints how to. The books come from
# the commits in scripts/original.yaml, and everything else from HEAD.
#
# What isn't the original's: the covers are today's, and the Evolution books'
# post-8th tables have today's form (scripts/original.py), and three entries
# have an id for the links to them.
#
# books/_original.md, which only this edition has, holds its release notes, and
# tells the release workflow that it has no changes to highlight.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"
branch="${1:-original-edition}"
if git rev-parse -q --verify "refs/heads/$branch" >/dev/null; then
  echo "The branch $branch exists already: delete it or give another name." >&2
  exit 1
fi

work="$(mktemp -d)"
cleanup() {
  git worktree remove --force "$work/tree" 2>/dev/null || true
  rm -rf "$work"
}
trap cleanup EXIT
git worktree add -q --detach "$work/tree" HEAD
tree="$work/tree/books"

mapfile -t books < <(yq -r 'keys | .[]' scripts/original.yaml)
for book in "${books[@]}"; do
  commit="$(book="$book" yq -r '.[strenv(book)]' scripts/original.yaml)"
  rm -rf "${tree:?}/$book"
  git archive "$commit" "books/$book" | tar -x -C "$work/tree"
  # Today's cover, which later work retouched.
  rm -f "$tree/$book"/assets/cover.*
  git archive HEAD "books/$book/assets" | tar -x -C "$work/tree" --wildcards '*/assets/cover.*'
done
# A book converted since isn't in the original edition.
while read -r book; do
  [[ -d "$tree/$book" ]] || continue
  if ! printf '%s\n' "${books[@]}" | grep -qxF -- "$book"; then
    rm -rf "${tree:?}/$book"
    book="$book" yq -i '(.[].books) |= map(select(. != strenv(book)))' "$tree/_order.yaml"
  fi
done < <(yq -r '.[].books[]' books/_order.yaml)
yq -i 'map(select(.books | length > 0))' "$tree/_order.yaml"
# The post-8th chapter of Evolution (Races) printed its tables' file names
# instead of the tables, a layout bug (#62): take the fix.
git show c2631359:books/evolution-races/chapters/post_8th.typ >"$tree/evolution-races/chapters/post_8th.typ"
# Links between the originals to targets that only got an id of their own later
# (two entries share the title). The id isn't printed.
add_id() { sed -i "0,/^title: /s/^title: .*/&\nid: $2/" "$tree/$1"; }
add_id words-from-above/data/miracles/standard/neutral/level_4/communication.yaml communication-miracle
add_id wizards-grimoire/data/grimoire/grey/improved_detect_magic.yaml improved-detect-magic-glyph
add_id evolution-races/data/races/ishmaic/samila.yaml ishmaic-samila
# The titles are those the rows were first given (#97).
mkdir "$work/titled"
git archive 2a3f9065 books/evolution-classes books/evolution-races | tar -x -C "$work/titled"
python3 scripts/original.py "$tree" "$work/titled/books"
(cd "$work/tree" && scripts/generate.sh)
cat >"$tree/_original.md" <<'NOTES'
The original edition: every rulebook as first transcribed from its source, before any correction, rules answer, Almanac addition or reviewer's change.

This is the last edition that has been signed off. Everything since is in the pre-releases, each with every change since this edition highlighted, for review.

- Obvious typos were corrected while transcribing.
- The layout and the covers are today's.
- Other Realms has only its introduction: its chapters come from the Almanacs, so they are changes since.
NOTES

git -C "$work/tree" add -A
sha="$(git -C "$work/tree" commit-tree "$(git -C "$work/tree" write-tree)" \
  -p "$(git rev-parse '30daa1da^{commit}')" \
  -m "The original edition: every book as first transcribed" \
  -m "Assembled by scripts/original.sh from the commits in scripts/original.yaml; the layout, site and tools are $(git rev-parse --short HEAD)'s.")"
git branch "$branch" "$sha"
cat <<DONE
$branch is $(git rev-parse --short "$sha"). To release it as the latest edition, tag it with the
next version (scripts/next-version.sh) and push the tag:
  git tag <version> $branch && git push origin <version>
DONE
