# Proposals

`labyrinthe::books::gateway::proposals`

| | |
| --- | --- |
| Status | Planned · Phase 3 · Contribute |
| Parent | [`labyrinthe::books::gateway`](../README.md) |
| Sub-features | [`labyrinthe::books::gateway::proposals::preview`](preview.md)<br>[`labyrinthe::books::gateway::proposals::create`](create.md)<br>[`labyrinthe::books::gateway::proposals::validate`](validate/README.md)<br>[`labyrinthe::books::gateway::proposals::staleness`](staleness.md)<br>[`labyrinthe::books::gateway::proposals::pull_request`](pull_request.md)<br>[`labyrinthe::books::gateway::proposals::attribution`](attribution.md)<br>[`labyrinthe::books::gateway::proposals::status`](status.md)<br>[`labyrinthe::books::gateway::proposals::feedback`](feedback.md)<br>[`labyrinthe::books::gateway::proposals::revise`](revise.md)<br>[`labyrinthe::books::gateway::proposals::withdraw`](withdraw.md)<br>[`labyrinthe::books::gateway::proposals::quick_preview`](quick_preview.md)<br>[`labyrinthe::books::gateway::proposals::new_entry`](new_entry.md) |

## Overview

A proposal is one contributor's change to one or more units, with a summary and a reason. It becomes one pull request and follows it until it is released, closed or withdrawn.

## User stories

- As a contributor, I want my change handled from submission to release, so that I only have to describe it.

## Business rules

1. One proposal = one branch = one pull request.
2. A proposal changes units only: no files are added, removed or renamed (see "Later" features for new entries).
3. At most 10 units per proposal (see Size limits), to keep reviews small.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::gateway::abuse_controls::size_limits`](../abuse_controls/size_limits.md): Size limits
- [`labyrinthe::books::gateway::github_app`](../github_app.md): GitHub App
- [`labyrinthe::books::identity::contributors`](../../identity/contributors.md): Contributors

## Depends on

Features that must be delivered before it can be.

- [`labyrinthe::books::content::index`](../../content/index/README.md): Content index
- [`labyrinthe::books::ci::previews`](../../ci/previews/README.md): Public previews
- [`labyrinthe::books::identity::login`](../../identity/login/README.md): Sign-in

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::site::suggest_edit`](../../site/suggest_edit/README.md): Suggest an edit
- [`labyrinthe::books::mcp::write`](../../mcp/write/README.md): Write tools
- [`labyrinthe::books::word`](../../word/README.md): Word round trip
