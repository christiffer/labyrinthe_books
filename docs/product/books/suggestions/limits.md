---
fqn: labyrinthe::books::suggestions::limits
title: Limits
status: planned
milestone: suggestions
planned_changes: [word]
uses:
  - labyrinthe::books::suggestions::accounts
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Limits

`labyrinthe::books::suggestions::limits`

| | |
| --- | --- |
| Status | Planned · Suggestions · changes planned in Suggesting in Word |
| Parent | [`labyrinthe::books::suggestions`](README.md) |

## Overview

Each account can send only so many suggestions and reports a day, so that a mistake or misuse can't flood the committee.

## User stories

- As a member of the rules committee, I want a cap on suggestions per account, so that a runaway assistant can't send hundreds.

## Business rules

1. An account sends at most 20 suggestions and reports a day.
2. A contributor who reaches the limit is told when they can send again.
3. *Planned in Suggesting in Word:* An upload split into several suggestions counts as one against the daily limit.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::suggestions::accounts`](accounts/README.md): Contributor accounts (planned: Suggestions)

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
