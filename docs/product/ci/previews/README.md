# Public previews

`labyrinthe::books::ci::previews`

| | |
| --- | --- |
| Status | Planned · Suggestions |
| Parent | [`labyrinthe::books::ci`](../README.md) |
| Sub-features | [`labyrinthe::books::ci::previews::upload`](upload.md)<br>[`labyrinthe::books::ci::previews::retention`](retention.md) |

## Overview

Each PR's PDFs, changes PDFs and site, published at a public URL on our own hosting, because GitHub Actions artifacts can only be downloaded by people signed in to GitHub.

## User stories

- As a contributor without a GitHub account, I want to open the preview of my own change, so that I can check it before it is merged.

## Business rules

1. Only PRs from branches of this repository get previews (secrets aren't available to forks); gateway PRs always are.
2. Previews are public but not indexed (`noindex` header, `robots.txt`).
3. URL pattern: `https://<previews host>/pr/<n>/`, with an index page listing the files and the commit they were built from, so a stale preview is visible.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::platform::storage`](../../platform/storage.md): Storage

## Depends on

Features that must be delivered before it can be.

- [`labyrinthe::books::platform::hosting`](../../platform/hosting.md): Hosting

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::ci::compare`](../compare.md): Compare
- [`labyrinthe::books::gateway::proposals`](../../gateway/proposals/README.md): Proposals
- [`labyrinthe::books::gateway::proposals::pull_request`](../../gateway/proposals/pull_request.md): Pull request
