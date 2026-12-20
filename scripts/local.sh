#!/usr/bin/env bash
# Stand up everything on this computer with one command: the web site, the
# rules index, Rules in chat (the read-only MCP server) and Suggestions (the
# contribute server in its test mode: no sign-in, nothing sent to GitHub).
#
#   scripts/local.sh             # build the site and the index, then serve
#   scripts/local.sh --no-build  # serve what build/site/ and build/index/ hold
#
# Then:
#   http://localhost:1414                       the site, with search, the chat
#                                               page and "Suggest an edit" links
#   http://localhost:8000/mcp                   Rules in chat (connect an assistant)
#   http://localhost:8001/contribute/account    Suggestions (test mode)
#   http://localhost:8001/contribute/mcp        Suggestions' MCP endpoint
#
# Ctrl-C stops them all. Suggestions' requests are written to
# build/dev-data/filed/ (chat/dev.sh); delete build/dev-data/ to start afresh.
# Environment: READ_PORT (default 8000), CONTRIBUTE_PORT (default 8001). The
# site is served by pagefind, always on 1414.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
read_port="${READ_PORT:-8000}"
contribute_port="${CONTRIBUTE_PORT:-8001}"
build=1
case "${1:-}" in
  "") ;;
  --no-build) build=0 ;;
  *) echo "usage: $0 [--no-build]" >&2; exit 2 ;;
esac

export CHAT_URL="http://localhost:$read_port/mcp"
export SUGGEST_URL="http://localhost:$contribute_port/contribute/suggest"

if [[ $build == 1 ]]; then
  # With the PDFs, the chat page and the suggest links pointing at the servers below.
  "$root/scripts/site.sh"
  SITE_DIR="$root/build/site" "$root/scripts/rules-index.sh"
elif [[ ! -f $root/build/site/index.html || ! -f $root/build/index/manifest.json ]]; then
  echo "local.sh: nothing built yet: run it once without --no-build" >&2
  exit 1
fi

# Each server in a process group of its own, its output prefixed, all stopped together.
pids=()
start() { # start <name> <command…>
  local name="$1"
  shift
  setsid bash -c '"$@" 2>&1 | sed -u "s/^/['"$name"'] /"' _ "$@" &
  pids+=("$!")
}
stop() {
  trap - EXIT INT TERM
  for pid in "${pids[@]}"; do kill -- "-$pid" 2>/dev/null || true; done
  wait 2>/dev/null || true
}
trap stop EXIT
trap 'exit 130' INT TERM

start chat env MODE=read INDEX_DIR="$root/build/index" PORT="$read_port" HOST=127.0.0.1 METRICS_PORT=0 \
  devbox run -q --config "$root/chat" serve
start suggest env PORT="$contribute_port" devbox run -q --config "$root/chat" dev "$root/build/index"

for port in "$read_port" "$contribute_port"; do
  for _ in $(seq 120); do
    curl -s -o /dev/null --max-time 1 "http://localhost:$port/" && break
    sleep 1
  done
done

cat >&2 <<EOF

==> Everything is up (Ctrl-C stops it all):
  Site:          http://localhost:1414
  Rules in chat: $CHAT_URL
  Suggestions:   http://localhost:$contribute_port/contribute/account (test mode)

EOF
pagefind --site "$root/build/site" --serve 2>&1 | sed -u 's/^/[site] /'
