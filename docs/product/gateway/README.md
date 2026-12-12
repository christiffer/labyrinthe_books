# Gateway

`labyrinthe::books::gateway`

| | |
| --- | --- |
| Status | Planned · Read MCP |
| Parent | [`labyrinthe::books`](../README.md) |
| Sub-features | [`labyrinthe::books::gateway::api`](api.md)<br>[`labyrinthe::books::gateway::content_sync`](content_sync.md)<br>[`labyrinthe::books::gateway::search`](search.md)<br>[`labyrinthe::books::gateway::abuse_controls`](abuse_controls/README.md)<br>[`labyrinthe::books::gateway::github_app`](github_app.md)<br>[`labyrinthe::books::gateway::proposals`](proposals/README.md)<br>[`labyrinthe::books::gateway::issues`](issues/README.md) |

## Overview

The service between people and the repository: it keeps the content in sync and answers reads; later features add turning suggestions into pull requests. Every channel (the MCP server, later the site's editor) calls it, so the business rules live in one place.

## User stories

- As a member of the rules committee, I want every channel to obey the same rules, so that an answer or a change from chat is handled exactly like one from the site.

## Business rules

1. Channels are thin; business rules live only here.
2. For reading, it writes nothing to GitHub.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::platform::hosting`](../platform/hosting.md): Hosting

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
