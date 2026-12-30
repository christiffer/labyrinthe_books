#!/usr/bin/env bash
# The issues Rules in chat's monitoring keeps (#510), for chat-probe.yml and
# chat-report.yml. Needs GH_TOKEN and GH_REPO.
#
#   scripts/chat-issue.sh service
#       Prints the service-levels issue (label chat-service): the oldest open
#       one, created when there is none. When two runs create it at once, the
#       newer copy is closed as a duplicate of the older.
#   scripts/chat-issue.sh outage <title words> <title> <body>
#       Prints the open outage issue (label chat-outage) whose title contains
#       <title words>. When none is open it reopens, with <body> as a comment,
#       the one closed most recently if that was within 24 hours (a flapping
#       server keeps one issue), or else opens one with <title> and <body>.
set -euo pipefail

oldest_open() { # label [title words]
  local search=()
  [[ -n "${2:-}" ]] && search=(--search "in:title \"$2\"")
  gh issue list --label "$1" --state open "${search[@]}" --limit 100 \
    --json number --jq 'sort_by(.number) | .[0].number // empty'
}

case "${1:-}" in
  service)
    issue="$(oldest_open chat-service)"
    if [[ -z "$issue" ]]; then
      gh label create chat-service --color 0e8a16 --description "Rules in chat: service levels" 2>/dev/null || true
      issue="$(gh issue create --label chat-service --title "Rules in chat: service levels" \
        --body "Availability (monthly, chat-report.yml) and the time each release took to reach chat (chat-probe.yml). Targets: 99% of lookups over 28 days; every release within 24 hours." |
        grep -o '[0-9]*$')"
      oldest="$(oldest_open chat-service)"
      if [[ -n "$oldest" && "$oldest" != "$issue" ]]; then
        gh issue close "$issue" --reason "not planned" --comment "Duplicate of #$oldest." >/dev/null
        issue="$oldest"
      fi
    fi
    echo "$issue"
    ;;
  outage)
    words="$2" title="$3" body="$4"
    issue="$(oldest_open chat-outage "$words")"
    if [[ -n "$issue" ]]; then
      echo "$issue"
      exit 0
    fi
    cutoff="$(date -u -d '24 hours ago' +%FT%TZ)"
    issue="$(gh issue list --label chat-outage --state closed --search "in:title \"$words\"" --limit 20 \
      --json number,closedAt --jq "map(select(.closedAt >= \"$cutoff\")) | sort_by(.closedAt) | last | .number // empty")"
    if [[ -n "$issue" ]]; then
      gh issue reopen "$issue" --comment "Again: $body" >/dev/null
    else
      gh label create chat-outage --color b60205 --description "Rules in chat: the chat server is down or stale" 2>/dev/null || true
      issue="$(gh issue create --label chat-outage --title "$title" --body "$body" | grep -o '[0-9]*$')"
    fi
    echo "$issue"
    ;;
  *)
    sed -n '2,13p' "$0" >&2
    exit 2
    ;;
esac
