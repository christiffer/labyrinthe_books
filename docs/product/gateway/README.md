# Gateway

`labyrinthe::books::gateway`

| | |
| --- | --- |
| Status | Planned · Read MCP · changes planned in Suggestions |
| Parent | [`labyrinthe::books`](../README.md) |
| Sub-features | [`labyrinthe::books::gateway::api`](api.md)<br>[`labyrinthe::books::gateway::content_sync`](content_sync.md)<br>[`labyrinthe::books::gateway::search`](search.md)<br>[`labyrinthe::books::gateway::abuse_controls`](abuse_controls/README.md)<br>[`labyrinthe::books::gateway::github_app`](github_app.md)<br>[`labyrinthe::books::gateway::proposals`](proposals/README.md)<br>[`labyrinthe::books::gateway::issues`](issues/README.md) |

## Overview

The service between people and the repository: it keeps the content in sync and answers reads. Every channel (the MCP server first) calls it, so the business rules live in one place.

## User stories

- As a member of the rules committee, I want every channel to obey the same rules, so that every channel gives the same answer.

## Business rules

1. Channels are thin; business rules live only here.
2. For reading, it writes nothing to GitHub.
3. *Planned in Suggestions:* It writes to GitHub only through its GitHub App, and only to `suggest/*` branches, pull requests and issues.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::platform::hosting`](../platform/hosting.md): Hosting
- [`labyrinthe::books::gateway::github_app`](github_app.md): GitHub App. Planned in Suggestions.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
