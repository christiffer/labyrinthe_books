# Roles

`labyrinthe::books::identity::roles`

| | |
| --- | --- |
| Status | Planned · Phase 3 · Contribute |
| Parent | [`labyrinthe::books::identity`](README.md) |

## Overview

`reader` (anyone, signed in or not), `contributor` (may propose and report), `maintainer` (approves contributors, sees the audit log) and `suspended`.

## User stories

- As a maintainer, I want to suspend someone abusing the service, so that they can't open more pull requests.

## Business rules

1. Maintainers are set by the operator; the first maintainer is configured at deploy.
2. A suspended contributor's open proposals stay open on GitHub for maintainers to decide.
3. Merging is not a gateway role: maintainers merge on GitHub.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::identity::contributors`](contributors.md): Contributors
- [`labyrinthe::books::identity::approval`](approval.md): Contributor approval
- [`labyrinthe::books::gateway::abuse_controls`](../gateway/abuse_controls.md): Abuse controls
