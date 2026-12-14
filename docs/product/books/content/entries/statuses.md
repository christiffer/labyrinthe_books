---
fqn: labyrinthe::books::content::entries::statuses
title: Social statuses
status: existing
uses: []
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Social statuses

`labyrinthe::books::content::entries::statuses`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::content::entries`](README.md) |

## Overview

A social status (an Imperial Noble, a Yeoman, a Ritter order, a Pasha, a Neuronic Status) is kept as one entry: its ranks or stages, the effects of each, and what each costs.

## User stories

- As a player, I want a status's ranks, effects and costs in one place, so that I can plan which rank to buy next.
- As a member of the rules committee, I want a cost table that several statuses share kept once, so that their costs can't drift apart.

## Business rules

1. A status is bought either in ranks, set out in one or more rank tables, or in stages bought in turn.
2. A stage has its own cost and the table it is bought from.
3. The cost of each rank, by class or by type, is printed last, unless the status shares a cost table (rule 5).
4. Ranks the source doesn't print are left out, not invented.
5. Statuses that share a cost table print it once, after them.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
