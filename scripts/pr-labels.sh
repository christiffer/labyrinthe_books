#!/usr/bin/env bash
# Print the labels for a change, one per line: "book: <book>" for each book whose
# folder it touches, and "framework" if it touches anything else (the shared lib,
# the web site, scripts, CI, the docs).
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

git diff --name-only "$1...${2:-HEAD}" | awk -F/ '
  $1 == "books" && NF > 2 && $2 != "lib" { print "book: " $2; next }
  { framework = 1 }
  END { if (framework) print "framework" }' | sort -u
