---
component: index_publishing
title: Index publishing
status: planned
milestone: rules_in_chat
serves:
  - labyrinthe::books::chat::editions
  - labyrinthe::books::chat::freshness
  - labyrinthe::books::releases
---

# Index publishing

How each edition's [rules index](rules_index.md) reaches the [chat server](chat_server.md), and how fast.

## Editions

| Edition | Built from | When | Tool default |
| --- | --- | --- | --- |
| `released` | the latest release tag (not pre-releases) | `release.yml`, after the release is published | yes |
| `upcoming` | `main` | `check.yml`, on each push to main | no (`edition: "upcoming"`) |

- An upcoming entry whose `text_hash` differs from the released one carries `changed_since_release: true`, and the server says so (product `chat::editions` 3). An entry new since the release is marked `new`, and one removed is listed in `manifest.json`'s `removed`.
- A pre-release publishes nothing: the released edition stays the last real release.

## Delivery

**The index ships with the server.** The deploy job copies both editions into the server's static assets and deploys the server, so a lookup never fetches across the network and an index and the code that reads it are always deployed together.

- **On release:** `release.yml` builds the index from the tagged tree. It already builds the PDFs and site with the release's `VERSION`, so the index's links point at the released site. It then fetches the `upcoming` index from the latest `main` deploy (kept as a workflow artifact) and deploys both.
- **On push to main:** `check.yml` already builds every book and the site, so the index is one more step. A new `deploy-chat` job then fetches the `released` index (kept as an asset of the latest GitHub release, `rules-index-<version>.zip`) and deploys both.
- Concurrency group `deploy-chat`, so two pushes deploy in order and the last one wins.
- The deploy needs a host token as a repository secret (`CLOUDFLARE_API_TOKEN`). Pull requests from forks never get it: deploy runs only on `main` and on tags.

## Freshness

Time to answer from new text = CI time (`check`'s runs on main take a few minutes today) + the index step (to measure) + deploy time (about 30 s). That is well within the 15-minute target (product `chat::freshness` 2). The budget to watch is `check` growing past about 12 minutes as books are added. [Monitoring](monitoring.md) measures it: each deploy's `manifest.json` carries its commit and build time.

## Upcoming links
Upcoming entries' site links point at the released site, which may not have the section yet, or has it with other text. Proposal: an upcoming entry links to the GitHub source at its commit instead, and says so. Alternatively, publish an upcoming site under `/upcoming/` on Pages. That costs a second Pages deploy per push and blurs which site is the real one, so it is not proposed.
