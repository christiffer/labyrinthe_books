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

## Switched on by `CHAT_URL`
The probe and the monthly report run only when the repository variable `CHAT_URL` names the server's public address (`https://rules.christiffer.com/mcp`), so a fork, or this repository before the service is public, runs neither. The same variable puts the [connect page](connect_page.md) on the site. Setting it is the last step of going public, after the homelab's `public: true` ([Deployment](deployment.md)), and unsetting it is how the service is withdrawn from the site (product `chat` 5). Each release re-enables both schedules, since GitHub pauses scheduled workflows after 60 days without activity.

## Availability
**Indicator:** the share of lookups answered without error within 2 seconds, over 28 days, as the external probe sees them (the figure of record) and as the server counts its `tools/call` requests (the detail, over Prometheus's 10 days). The server being too busy (`overloaded`) is a failure; requests the rate limit refuses are in neither count. **Target:** 99% (product `chat::availability` 1–3). That allows about 6.7 hours of downtime in 28 days, so a homelab's reboots and upgrades fit if they are kept short.

- The server exports `chat_tool_calls_total{tool, outcome}` (`ok`, `tool_error`, `invalid_args`, `server_error`, `overloaded`) and `chat_tool_call_duration_seconds{tool, outcome}` (a histogram with a 2 s bucket), measured from each request's arrival, for every `tools/call` that reaches it, the ones refused before the tool runs included. Every tool and outcome series exists from zero. It exports no arguments and no IPs.
- A good lookup is `ok`, `tool_error` (an unknown ref answered helpfully is a good answer) or `invalid_args` (the client's mistake, answered) in under 2 s; `server_error` and `overloaded` (refused by the server's concurrency cap) are bad. Requests refused by the ingress's rate limit never reach the server, so they are in neither count.
- Server metrics can't see an outage of the whole homelab or its uplink, so the **external probe** is the indicator of record. It samples: GitHub can delay or skip scheduled runs, so a missed run counts neither way, and an outage shorter than the gap between runs can be missed. Every 5 minutes it opens an MCP session, calls `list_books`, `search` and `read_entry` on a known entry, and checks the answer and the time. A run fails exactly when the probe does, and two failed probes in a row open an outage issue (one reopened if it closed within 24 hours), so a flapping server doesn't open one per sample. The server's metrics show the error budget in detail, and the probe shows what players see.
- Recording rules and burn-rate alerts (1 h and 6 h) are a `PrometheusRule` in `chat/deploy/`. The homelab's Alertmanager has no receivers yet, so they show in Grafana and page no one. The probe writes its results to a long-lived issue, and a monthly workflow (`chat-report.yml`) posts the 28-day figure there, with a reminder to re-check the connect page's steps against the vendors' help pages (product `chat::connecting` 4).

## Freshness
**Indicator:** the time from a release until the server serves its index. **Target:** 24 hours, for every release except pre-releases (product `chat::freshness` 1–2).

- `list_books` (and, inside the cluster, `/readyz` and `chat_index_info{edition, commit}` in the metrics) reports the edition being served. The health checks aren't public: they are on the internal port with the metrics.
- The probe compares the served edition with the newest GitHub release that has a rules index (a release without one can't reach chat, so it isn't waited for). When they differ it records the time since the release was published, and once that time passes 1 hour it opens an issue, well before the 24-hour target. That also catches a failed image build or a stuck GitOps controller. When a new edition is served, it records the release-to-serving time against the target, if the probe just before saw the older edition; otherwise (the probe just enabled, after downtime) it records the time as unknown. A server that reports no edition fails the probe.

## Contributing
*Planned in Suggestions.* No service level is set for contributing. The contribute mode exports `chat_requests_filed_total{kind, outcome}` (`ok`, `github_error`, `limited`, `suspended`, `not_ready`, `checks_failed`, `not_agreed`; `not_ready` is an account without a name or the current terms, or contributing not open yet, which none of the others describes), `chat_requests_day_total` (the last 24 hours, against `chat_requests_day_limit`, which is `MAX_REQUESTS_PER_DAY`, so the 80% alert needs no copy of the setting); kube-state-metrics gives the backup CronJob's last success (`kube_cronjob_status_last_successful_time`). Alerts (`chat/deploy/prometheusrule-contribute.yaml`, recorded like the others) fire when the latest filing in the last 24 hours failed on GitHub with none succeeding since (one failure is enough, since suggestions are rare; promtool tests in `chat/tests/alerts/`), the day's total for everyone passes 80% of its cap, or the last backup is over two days old. The probe doesn't sign in, so it only checks that `/contribute/suggest` answers.
