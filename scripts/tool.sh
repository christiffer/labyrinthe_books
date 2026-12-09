#!/usr/bin/env bash
# Run a devbox-pinned tool: directly inside the devbox environment, or through
# `devbox run` outside it (e.g. the git hook run from an editor).
#
#   scripts/tool.sh typstyle --inplace books/lib/book.typ
set -euo pipefail

if ! command -v "$1" >/dev/null && [[ -z "${DEVBOX_SHELL_ENABLED:-}" ]] && command -v devbox >/dev/null; then
  exec devbox run -q -- "$@"
fi
exec "$@"
