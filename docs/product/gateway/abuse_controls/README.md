# Abuse controls

`labyrinthe::books::gateway::abuse_controls`

| | |
| --- | --- |
| Status | Planned · Phase 2 · Read |
| Parent | [`labyrinthe::books::gateway`](../README.md) |
| Sub-features | [`labyrinthe::books::gateway::abuse_controls::rate_limits`](rate_limits.md)<br>[`labyrinthe::books::gateway::abuse_controls::size_limits`](size_limits.md)<br>[`labyrinthe::books::gateway::abuse_controls::new_contributors`](new_contributors.md) |

## Overview

Limits that keep the service and the repository usable when anyone may propose: rate limits, size limits and tighter limits for new contributors. Suspension is a role (identity).

## User stories

- As a member of the rules committee, I want one person unable to flood the repository, so that the review queue stays manageable.

## Business rules

1. Every limit is a setting; the numbers in the sub-features are defaults.
2. A limit answers with a clear message and when to retry.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::identity::roles`](../../identity/roles.md): Roles

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::gateway::api`](../api.md): Gateway API
- [`labyrinthe::books::gateway::issues::report`](../issues/report.md): Report an issue
- [`labyrinthe::books::word::import::upload`](../../word/import/upload.md): Upload
