# Contribution limits

`labyrinthe::books::gateway::abuse_controls::contribution_limits`

| | |
| --- | --- |
| Status | Planned · Suggestions · changes planned in Word round trip |
| Parent | [`labyrinthe::books::gateway::abuse_controls`](README.md) |

## Overview

How much one contributor may submit, and how big one change may be.

## User stories

- As a member of the rules committee, I want one person unable to flood the review queue, and suggestions small enough to review, so that a big rewrite comes through the committee's own process.

## Business rules

1. 20 proposals and 10 issues per contributor a day.
2. 20,000 characters of new text per unit; 10 units per proposal.
3. 10 open proposals per contributor at once.
4. *Planned in Word round trip:* A Word import over the unit limit is split into one proposal per chapter instead of being refused.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::identity::roles`](../../identity/roles.md): Roles

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::gateway::proposals`](../proposals/README.md): Proposals
- [`labyrinthe::books::gateway::issues::report`](../issues/report.md): Report an issue
- [`labyrinthe::books::word::import::upload`](../../word/import/upload.md): Upload
