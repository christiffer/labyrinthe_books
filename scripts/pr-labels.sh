#!/usr/bin/env bash
# Print the labels for a change, one per line: "book: <book>" for each book whose
# folder it touches, and "framework" if it touches anything else (the shared lib,
# the web site, scripts, CI, the docs).
#
# A book that includes another book's file (shared content, #161) is touched
# too when that file changes: a file under books/<book>/ that names the file's
# root-relative path ("/books/<other>/text/x.md": a chapter, an include line in
# Markdown, a path in a data file), or a .typ file that names, for a data file,
# the other book's "/books/<other>/data/_files.yaml". Evolution (Classes) also
# prints the by-level tables of every class with an "at 8th level" section
# (`at_8th`, #600), so such a class's file touches it.
#
#   scripts/pr-labels.sh <base> [head]   # what head changed since it left base
#                                        # (git diff base...head; head: HEAD)
#
# The Label workflow puts these labels on pull requests, and
# scripts/release-notes.sh groups a release's pull requests by them.
set -euo pipefail

if [[ $# -lt 1 ]]; then
  echo "usage: $0 <base> [head]" >&2
  exit 2
fi
head="${2:-HEAD}"

mapfile -t changed < <(git diff --name-only "$1...$head")

{
  printf '%s\n' "${changed[@]}" | awk -F/ '
    NF == 0 { next }
    $1 == "books" && NF > 2 && $2 != "lib" { print "book: " $2; next }
    { framework = 1 }
    END { if (framework) print "framework" }'

  # The books that include a changed file from another book.
  patterns=() files=()
  for f in "${changed[@]}"; do
    [[ "$f" == books/*/* && "$f" != books/lib/* ]] || continue
    patterns+=(-e "/$f")
    book="${f#books/}" book="${book%%/*}"
    [[ "$f" == "books/$book/data/"* ]] && files+=(-e "/books/$book/data/_files.yaml")
  done
  classes=()
  for f in "${changed[@]}"; do
    [[ "$f" == books/*/data/*.yaml ]] && classes+=("$f")
  done
  if ((${#classes[@]})) && git grep -q '^at_8th:' "$head" -- "${classes[@]}"; then
    echo "book: evolution-classes"
  fi
  # A book's own _files.yaml names its own files; it labels only that book.
  {
    if ((${#patterns[@]})); then
      git grep -l -F "${patterns[@]}" "$head" -- \
        ':(glob)books/*/**/*.typ' ':(glob)books/*/**/*.md' ':(glob)books/*/**/*.yaml' || true
    fi
    if ((${#files[@]})); then
      git grep -l -F "${files[@]}" "$head" -- ':(glob)books/*/**/*.typ' || true
    fi
  } | awk -F/ '{ sub(/^[^:]*:/, ""); if ($2 != "lib") print "book: " $2 }'
} | sort -u
