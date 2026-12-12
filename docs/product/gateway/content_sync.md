# Content sync

`labyrinthe::books::gateway::content_sync`

| | |
| --- | --- |
| Status | Planned · Read MCP · changes planned in Suggestions |
| Parent | [`labyrinthe::books::gateway`](README.md) |

## Overview

Keeps a checkout of the repository and builds the content index for both editions whenever `main` moves or a release is published.

## User stories

- As a reader, I want answers from the rules as they are now, so that a fix merged this morning is used this afternoon.

## Business rules

1. Triggered by a repository webhook (`push` to `main`, `release` published), with a periodic poll as a fallback.
2. The new index is built beside the old one and swapped in when complete; reads never see a half-built index.
3. A failed build keeps serving the previous index and raises an alert.
4. *Planned in Suggestions:* Webhooks arrive through the GitHub App instead of a repository webhook.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::index`](../content/index/README.md): Content index
- [`labyrinthe::books::build::toolchain::image`](../build/toolchain/image.md): Toolchain image
- [`labyrinthe::books::platform::secrets`](../platform/secrets.md): Secrets
- [`labyrinthe::books::platform::monitoring`](../platform/monitoring.md): Monitoring
- [`labyrinthe::books::gateway::github_app`](github_app.md): GitHub App. Planned in Suggestions.

## Depends on

Features that must be delivered before it can be.

- [`labyrinthe::books::content::index`](../content/index/README.md): Content index

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::gateway::search`](search.md): Search
