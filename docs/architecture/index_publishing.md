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

- **The server code always comes from the tip of main**, whoever starts the build, so `latest` is always the newest code with the latest full release's index. A release tagged before a code fix can't roll the fix back.
- **On release:** `release.yml` builds the index from the tagged tree. It already builds the PDFs and site with the release's `VERSION`, so the index's links and pages match the released site and PDFs. It attaches the index to the release (`rules-index-<version>.zip`), then builds and pushes the image: `v<version>` with that release's own index, and `latest` if it is the latest full release. If the index fails to build, the PDFs and site still go out, no image is built, and the run fails so that it shows.
- **On a change to the server's code** (a push to main touching `chat/`): a `chat-image` job builds the image with the latest full release's index, downloaded from that release, and pushes it as `latest`. A code fix doesn't wait for a release. Until a full release has an index there is nothing to serve, and the job does nothing; any other failure (a download, the registry) fails it.
- **On every PR and push**, `check` builds the index from the working tree, which tests the export without publishing anything. PRs touching `chat/` also build the image with the test index through the same workflow, without pushing it.
- Tags: `sha-<code commit>-<edition>` on every image, `v<version>` for a release, and `latest`, which is what the cluster follows. A PR never moves `latest`. The image's labels carry the code's commit, the edition (`v26.12.1`) and the index's commit, as `manifest.json` does the last two.
- Concurrency: builds of `latest` share a group and run one at a time, in the order they start, each reading main and the latest release when it starts, so the last to push is the newest. One waiting that a newer one replaces loses nothing. A release's own build has a group of its own and is never cancelled, so its `v<version>` is always pushed.
- Pushing to GHCR uses the workflow's own `GITHUB_TOKEN` (`packages: write`), so no extra secret is needed. Publishing is allowed only from main or a `v*` tag.
- The package is **public**, like the repository and the PDFs, and the homelab pulls it anonymously (see [Deployment](deployment.md)). GHCR makes a new package private, so it is set public by hand after the first push.

## Freshness
Time from a release to answers from it = the release workflow (minutes) + the image build and push (about a minute) + Image Updater's next poll of the registry (every 2 minutes; see [Deployment](deployment.md#rolling-out-a-new-image)) and the rollout. That is far inside the 24-hour target (product `chat::freshness` 2). The target mainly guards against a deploy that silently didn't happen, which [Monitoring](monitoring.md) checks.
