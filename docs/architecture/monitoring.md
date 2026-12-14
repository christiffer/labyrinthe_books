---
component: monitoring
title: Monitoring
status: planned
milestone: rules_in_chat
serves:
  - labyrinthe::books::chat::availability
  - labyrinthe::books::chat::freshness
---

# Monitoring

How the two service levels are measured (the product pages say "not measured yet": this is how they will be).

## Availability
**Indicator:** the share of lookups (`tools/call` requests) answered without error within 2 seconds, over 28 days. **Target:** 99% (product `chat::availability` 1–2).

- The Worker writes one data point per tool call to Workers Analytics Engine: tool, edition, outcome (`ok`, `tool_error`, `rate_limited`, `server_error`) and duration. It writes no arguments and no IP.
- A good lookup is `ok` or `tool_error` (an unknown ref answered helpfully is a good answer) in under 2 s. `rate_limited` is left out of both the good count and the total. `server_error`, and a lookup slower than 2 s, count against the indicator.
- Real traffic will be thin at first, so a synthetic probe adds a steady baseline: a scheduled GitHub Actions workflow, every 15 minutes, calls `list_books`, `search` and `read_entry` on a known entry and checks the answer. The probe's own success rate is reported alongside.
- A monthly report: a scheduled workflow queries Analytics Engine and posts the 28-day figure to an issue. A dashboard is not needed yet.

## Freshness
**Indicator:** the time from a release, or a push to main, until the server serves the index of that commit. **Target:** 15 minutes for 95% (product `chat::freshness` 1–2).

- The deploy job records the commit's push time (or the release's publish time) and the deploy's finish time. It checks that `/mcp` serves the new `manifest.json` commit, then writes the difference to the job summary and to Analytics Engine.
- A deploy that fails counts as stale until the next one succeeds. The probe also compares the served commit with `main`'s head and alerts (an issue) when they've differed for more than 30 minutes.
