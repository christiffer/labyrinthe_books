#!/usr/bin/env bash
# Run a tool that only authoring needs: ImageMagick (`magick`) or Ghostscript
# (`gs`).
#
#   scripts/authoring.sh magick books/o-insight/assets/cover.jpeg -resize 150x thumb.jpg
#   devbox run magick …   # the same, with paths from the repository root
#
# Only book covers need them (scripts/new-book.sh, the convert-book skill), so
# they are pinned in their own Devbox project, scripts/authoring/, rather than
# in devbox.json: CI would install and cache their image libraries (#99).
# (`devbox shellenv` rather than `devbox run`, which starts in the project's
# folder and expands `$` in arguments.)
set -euo pipefail

if [[ $# -eq 0 ]]; then
  echo "usage: scripts/authoring.sh <command> [args…]   (magick, gs)" >&2
  exit 2
fi
eval "$(devbox shellenv -q --install --config "$(dirname "${BASH_SOURCE[0]}")/authoring")"
exec "$@"
