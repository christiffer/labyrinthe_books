#!/usr/bin/env bash
# Print a release's notes as Markdown: the pull requests merged since the
# previous release, under a heading per book they change and one for the
# framework, with a link to each book's changes PDF.
#
#   scripts/release-notes.sh <tag> [previous-tag]   # default previous: the
#                                                   # release before <tag>
#
# A pull request goes under every book it has a "book: <book>" label for, and
# under Framework if it has the "framework" label (the Label workflow adds them
# from scripts/pr-labels.sh; fix a wrong one on the pull request by hand). One
# with neither label, such as one merged before that workflow existed, is grouped
# by the files its merge changed instead.
#
# A pull request that closes requests filed through Suggestions (#565) credits
# each one's contributor: "suggested by <name>" for a suggestion, "reported by
# <name>" for a problem report, from the request's hidden block, and only in an
# issue the suggestions bot opened (scripts/take_up.py credit; SUGGESTIONS_BOT,
# its login, if it isn't labyrinthe-suggestions[bot]). The names are escaped, and
# nothing in them links, mentions or references anything.
#
# Needs gh, signed in, yq and python3. Used by the release workflow.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"

if [[ $# -lt 1 ]]; then
  echo "usage: $0 <tag> [previous-tag]" >&2
  exit 2
fi
tag="$1"
for ref in "$tag" ${2:+"$2"}; do
  if ! git rev-parse -q --verify "$ref^{commit}" >/dev/null; then
    echo "No such tag or commit: $ref" >&2
    exit 1
  fi
done
prev="${2-$(git describe --tags --abbrev=0 --match 'v[0-9][0-9].[0-9][0-9].*' "$tag^" 2>/dev/null || true)}"
version="${tag#v}"
repo="${GITHUB_REPOSITORY:-$(gh repo view --json nameWithOwner --jq .nameWithOwner)}"

# Whom a pull request credits, for the requests it closes in this repository
# ("suggested by Ana and Ben", "reported by Cy", or both), or nothing.
credit_for() {
  local n
  gh pr view "$1" --json closingIssuesReferences \
    --jq ".closingIssuesReferences[].url | select(startswith(\"https://github.com/$repo/issues/\")) | split(\"/\") | last" 2>/dev/null |
    while read -r n; do
      [[ "$n" =~ ^[0-9]+$ ]] && gh issue view "$n" --json author,body </dev/null 2>/dev/null || true
    done | python3 -I "$root/scripts/take_up.py" credit || true
}

declare -A notes # label -> Markdown list of its pull requests
other=""
while read -r sha subject; do
  [[ "$subject" =~ ^Merge\ pull\ request\ \#([0-9]+)\  ]] || continue
  pr="${BASH_REMATCH[1]}"
  mapfile -t info < <(gh pr view "$pr" --json title,labels --jq '.title, .labels[].name' || true)
  credit="$(credit_for "$pr")"
  line="- ${info[0]:-Pull request} (#$pr)${credit:+, $credit}"$'\n'
  labels=()
  for l in "${info[@]:1}"; do
    [[ "$l" == "book: "* || "$l" == framework ]] && labels+=("$l")
  done
  if [[ ${#labels[@]} -eq 0 ]]; then
    mapfile -t labels < <(scripts/pr-labels.sh "$sha^1" "$sha^2")
  fi
  [[ ${#labels[@]} -eq 0 ]] && other+="$line"
  for l in "${labels[@]}"; do notes["$l"]+="$line"; done
done < <(git log --first-parent --merges --reverse --format='%H %s' "${prev:+$prev..}$tag")

# The book's title in <tag>, or its folder name if it's gone.
book_title() {
  local title
  title="$(git show "$tag:books/$1/book.yaml" 2>/dev/null | yq '.title // ""' 2>/dev/null || true)"
  echo "${title:-$1}"
}

mapfile -t book_labels < <(printf '%s\n' "${!notes[@]}" | grep '^book: ' | sort)
for l in "${book_labels[@]}"; do
  book="${l#book: }"
  echo "## $(book_title "$book")"
  echo
  printf '%s' "${notes[$l]}"
  if [[ -n "$prev" ]] && git cat-file -e "$prev:books/$book/main.typ" 2>/dev/null &&
    git cat-file -e "$tag:books/$book/main.typ" 2>/dev/null; then
    file="$book-$version-changes.pdf"
    echo
    echo "The book with its rules changes since $prev highlighted: [$file](https://github.com/$repo/releases/download/$tag/$file)"
  elif [[ -n "$prev" ]] && git cat-file -e "$tag:books/$book/main.typ" 2>/dev/null; then
    echo
    echo "New in this release."
  fi
  echo
done
if [[ -n "${notes[framework]:-}" ]]; then
  echo "## Framework"
  echo
  echo "The build, the shared layout, the web site and the tooling."
  echo
  printf '%s' "${notes[framework]}"
  echo
fi
if [[ -n "$other" ]]; then
  echo "## Other changes"
  echo
  printf '%s' "$other"
  echo
fi
if [[ -n "$prev" ]]; then
  echo "**Full changelog**: https://github.com/$repo/compare/$prev...$tag"
fi
