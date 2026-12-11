#!/usr/bin/env bash
# Run ImageMagick (`magick`).
#
#   scripts/magick.sh books/o-insight/assets/cover.jpeg -resize 150x thumb.jpg
#   devbox run magick …   # the same, with paths from the repository root
#
# Only authoring needs it (scripts/new-book.sh, the convert-book skill), so it
# is pinned in its own Devbox project, scripts/authoring/, rather than in
# devbox.json: CI would install and cache its ~100 MB of image libraries.
# (`devbox shellenv` rather than `devbox run`, which starts in the project's
# folder and expands `$` in arguments.)
set -euo pipefail

eval "$(devbox shellenv -q --install --config "$(dirname "${BASH_SOURCE[0]}")/authoring")"
exec magick "$@"
