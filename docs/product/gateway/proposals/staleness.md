# Staleness

`labyrinthe::books::gateway::proposals::staleness`

| | |
| --- | --- |
| Status | Planned · Phase 3 · Contribute |
| Parent | [`labyrinthe::books::gateway::proposals`](README.md) |

## Overview

An edit is made against the text it was read from (its base hash). If the unit has changed on `main` since, the edit is stale.

## User stories

- As a contributor, I want to be told that someone changed this text since I read it, so that I don't undo their change.

## Business rules

1. A stale unit is refused with both texts (base and current); the contributor re-edits against the current one.
2. Other units of the same proposal are not applied either: a proposal is applied whole or not at all.
3. After the PR is open, `main` moving is GitHub's concern (merge conflicts), not the gateway's.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::index::units`](../../content/index/units/README.md): Units

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::gateway::proposals::preview`](preview.md): Proposal preview
- [`labyrinthe::books::gateway::proposals::create`](create.md): Create a proposal
