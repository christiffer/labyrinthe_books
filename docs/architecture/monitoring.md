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

Two vantage points, because the server is on a homelab and its uplink is part of what players experience:
- **Inside the cluster:** Prometheus scrapes the server's `/metrics`.
- **Outside it:** a scheduled GitHub Actions probe calls the public address, as a player's assistant would.

## Availability
**Indicator:** the share of lookups (`tools/call` requests) answered without error within 2 seconds, over 28 days. **Target:** 99% (product `chat::availability` 1–2). That allows about 6.7 hours of downtime in 28 days, so a homelab's reboots and upgrades fit if they are kept short.

- The server exports `chat_tool_calls_total{tool, edition, outcome}` (`ok`, `tool_error`, `server_error`) and `chat_tool_call_duration_seconds{tool}` (a histogram with a 2 s bucket). It exports no arguments and no IPs.
- A good lookup is `ok` or `tool_error` (an unknown ref answered helpfully is a good answer) in under 2 s. Requests refused by the ingress's rate limit never reach the server, so they are in neither count.
- Server metrics can't see an outage of the whole homelab or its uplink, so the **external probe** is the indicator of record. Every 5 minutes it calls `list_books`, `search` and `read_entry` on a known entry, and checks the answer and the time. The server's metrics show the error budget in detail, and the probe shows what players see.
- Recording rules and an alert (burn rate over 1 h and 6 h) go wherever the homelab's Prometheus rules live. The probe writes its results to a long-lived issue, and a monthly workflow posts the 28-day figure there.

## Freshness
**Indicator:** the time from a release, or a push to main, until the server serves the index of that commit. **Target:** 15 minutes for 95% (product `chat::freshness` 1–2).

- `/readyz` (and `chat_index_info{edition, commit}` in the metrics) reports the commits being served.
- The probe compares the served `upcoming` commit with `main`'s head, and the served `released` commit with the latest release. For each new commit it records how long the server took to serve it, measured from the commit's push to main. It opens an issue when they have differed for more than 30 minutes, which also catches a stuck GitOps controller.
