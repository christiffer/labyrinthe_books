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

**The index ships inside the server's image.** Each build makes a new container image with both editions in it (`ghcr.io/christiffer/labyrinthe-chat`), so a lookup never fetches across the network, and an index and the code that reads it are always deployed together. CI never reaches into the homelab: it only pushes the image, and the cluster pulls it (see [Deployment](deployment.md)).

- **On release:** `release.yml` builds the index from the tagged tree. It already builds the PDFs and site with the release's `VERSION`, so the index's links point at the released site. It attaches the index to the release (`rules-index-<version>.zip`), then builds the image with it and the latest `upcoming` index.
- **On push to main:** `check.yml` already builds every book and the site, so the index is one more step. It uploads the index as an artifact (`rules-index-upcoming`). A new `chat-image` job then fetches the `released` index from the latest release, builds the image with both editions, and pushes it.
- Tags: `sha-<commit>` on every image, `main` for the latest; the release also tags `v<version>`. The image's labels and `manifest.json` carry both editions' commits.
- Concurrency group `chat-image`, so two pushes build in order and the last one wins.
- Pushing to GHCR uses the workflow's own `GITHUB_TOKEN` (`packages: write`), so no extra secret is needed. Pull requests, forks included, build the image as a test but never push it.

## Upcoming links
Upcoming entries' site links point at the released site, which may not have the section yet, or has it with other text. Proposal: an upcoming entry links to the GitHub source at its commit instead, and says so. Alternatively, publish an upcoming site under `/upcoming/` on Pages. That costs a second Pages deploy per push and blurs which site is the real one, so it is not proposed.
