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

How the released edition's [rules index](rules_index.md) reaches the [chat server](chat_server.md), and how fast.

## One edition: the latest release
The chat server serves only the latest release (not pre-releases), never `main` (product `chat::editions` 1). Releases are planned about once a quarter, so changes accepted since a release wait for the next one, as they do in the PDFs and on the site.

## Delivery
**The index ships inside the server's image** (`ghcr.io/christiffer/labyrinthe-chat`), so a lookup never fetches across the network, and an index and the code that reads it are always deployed together. CI never reaches into the homelab: it pushes the image, and the cluster's Image Updater notices it (see [Deployment](deployment.md)).

- **On release:** `release.yml` builds the index from the tagged tree. It already builds the PDFs and site with the release's `VERSION`, so the index's links and pages match the released site and PDFs. It attaches the index to the release (`rules-index-<version>.zip`), then builds and pushes the image.
- **On a change to the server's code** (a push to main touching `chat/`): a `chat-image` job builds the image with the latest release's index, downloaded from that release, and pushes it. A code fix doesn't wait for a release.
- **On every PR and push**, `check` builds the index from the working tree, which tests the export without publishing anything. PRs touching `chat/` also build the image without pushing it.
- Tags: `sha-<commit>` on every image, and `latest`, which is what the cluster follows. A PR never moves `latest`. The image's labels and `manifest.json` carry the edition (`v26.12.1`) and its commit.
- Concurrency group `chat-image`, so builds push in order.
- Pushing to GHCR uses the workflow's own `GITHUB_TOKEN` (`packages: write`), so no extra secret is needed.

## Freshness
Time from a release to answers from it = the release workflow (minutes) + the image build and push (about a minute) + Image Updater's next poll of the registry (every 2 minutes; see [Deployment](deployment.md#rolling-out-a-new-image)) and the rollout. That is far inside the 24-hour target (product `chat::freshness` 2). The target mainly guards against a deploy that silently didn't happen, which [Monitoring](monitoring.md) checks.
