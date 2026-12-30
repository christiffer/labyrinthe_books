#!/usr/bin/env bash
# Runs the contribute mode in its test mode (DEV_NO_AUTH=1) on this computer:
# no sign-in, and nothing is sent to GitHub (requests are written to
# DATA_DIR/filed/). See README.md, Running a test version locally.
#
#   devbox run --config chat dev [INDEX_DIR]
#
# INDEX_DIR: a rules index (default: build/index/ from `devbox run
# rules-index` if it is there, else the tests' made-up fixture index).
# Environment: PORT (default 8001), DATA_DIR (default build/dev-data/, kept
# between runs; delete it to start afresh), and any of app.py's or
# contribute/web.py's (GITHUB_APP_* files for real: it says so loudly).
set -euo pipefail

chat="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
root="$(dirname "$chat")"

index="${1:-}"
if [ -n "$index" ]; then
  # Relative to the current folder, else to the repository's root.
  if [ ! -d "$index" ] && [ -d "$root/$index" ]; then index="$root/$index"; fi
elif [ -f "$root/build/index/manifest.json" ]; then
  index="$root/build/index"
else
  index="$chat/tests/fixtures/index"
fi
if [ ! -f "$index/manifest.json" ]; then
  echo "dev.sh: no rules index in $index (build one with: devbox run rules-index)" >&2
  exit 1
fi

port="${PORT:-8001}"
export MODE=contribute
export DEV_NO_AUTH=1
export INDEX_DIR="$(cd "$index" && pwd)"
export PORT="$port"
export HOST="${HOST:-127.0.0.1}"
export PUBLIC_URL="${PUBLIC_URL:-http://localhost:$port}"
export METRICS_PORT="${METRICS_PORT:-0}"
export DATA_DIR="${DATA_DIR:-$root/build/dev-data}"
mkdir -p "$DATA_DIR"

cat >&2 <<EOF
Contribute (test mode): $PUBLIC_URL/contribute/account
  MCP endpoint:  $PUBLIC_URL/contribute/mcp (no sign-in)
  Suggest page:  $PUBLIC_URL/contribute/suggest?ref=<book>:<slug>
  Index:         $INDEX_DIR
  Data:          $DATA_DIR (filed requests in filed/)
EOF
cd "$chat"
exec uv run --frozen labyrinthe-chat
