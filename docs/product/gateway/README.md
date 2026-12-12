# Gateway

`labyrinthe::books::gateway`

| | |
| --- | --- |
| Status | Planned · Phase 2 · Read |
| Parent | [`labyrinthe::books`](../README.md) |
| Sub-features | [`labyrinthe::books::gateway::api`](api.md)<br>[`labyrinthe::books::gateway::content_sync`](content_sync.md)<br>[`labyrinthe::books::gateway::search`](search.md)<br>[`labyrinthe::books::gateway::github_app`](github_app.md)<br>[`labyrinthe::books::gateway::proposals`](proposals/README.md)<br>[`labyrinthe::books::gateway::issues`](issues/README.md)<br>[`labyrinthe::books::gateway::abuse_controls`](abuse_controls/README.md)<br>[`labyrinthe::books::gateway::audit_log`](audit_log.md)<br>[`labyrinthe::books::gateway::notifications`](notifications.md) |

## Overview

The service between people and the repository: it keeps the content in sync, answers reads, and turns proposed changes into pull requests. Every channel (MCP, the site's editor, Word import) calls it, so the business rules live in one place.

## User stories

- As a member of the rules committee, I want every channel to obey the same rules, so that a change from chat is checked exactly like one from the site.

## Business rules

1. Channels are thin; validation, staleness, attribution and PR creation happen only here.
2. The gateway writes to GitHub only through its GitHub App, and only to `suggest/*` branches, pull requests and issues.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::platform::hosting`](../platform/hosting.md): Hosting

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
