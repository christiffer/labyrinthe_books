# Size limits

`labyrinthe::books::gateway::abuse_controls::size_limits`

| | |
| --- | --- |
| Status | Planned · Phase 3 · Contribute |
| Parent | [`labyrinthe::books::gateway::abuse_controls`](README.md) |

## Overview

How big a single change may be.

## User stories

- As a member of the rules committee, I want suggestions small enough to review, so that a huge rewrite comes through the committee's own process instead.

## Business rules

1. 20,000 characters of new text per unit; 10 units per proposal (Word imports split by chapter instead).
2. 10 open proposals per contributor at once.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::gateway::proposals`](../proposals/README.md): Proposals
