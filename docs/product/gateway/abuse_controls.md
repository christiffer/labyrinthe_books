# Abuse controls

`labyrinthe::books::gateway::abuse_controls`

| | |
| --- | --- |
| Status | Planned · Phase 2 · Read |
| Parent | [`labyrinthe::books::gateway`](README.md) |

## Overview

Limits that keep the service and the repository usable: rate limits, size limits and suspension.

## User stories

- As a maintainer, I want one person unable to flood the repository, so that the review queue stays manageable.

## Business rules

1. Defaults (settings): anonymous reads 60 requests per minute per IP; 20 proposals and 10 issues per contributor per day; 20,000 characters per unit; 10 open proposals per contributor at once.
2. Limits answer with a clear message and when to retry.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::identity::roles`](../identity/roles.md): Roles

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::gateway::api`](api.md): Gateway API
- [`labyrinthe::books::gateway::issues::report`](issues/report.md): Report an issue
- [`labyrinthe::books::word::import::upload`](../word/import/upload.md): Upload
