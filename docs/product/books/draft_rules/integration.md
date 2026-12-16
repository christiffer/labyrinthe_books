---
fqn: labyrinthe::books::draft_rules::integration
title: Integrating an approved rule
status: planned
milestone: draft_rules
uses:
  - labyrinthe::books::draft_rules::approval
  - labyrinthe::books::review
  - labyrinthe::books::releases
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Integrating an approved rule

`labyrinthe::books::draft_rules::integration`

| | |
| --- | --- |
| Status | Planned · Draft rules and review documents |
| Parent | [`labyrinthe::books::draft_rules`](README.md) |

## Overview

An approved draft rule becomes a proposal to change its books, made in one step from its approved revision. The proposal is previewed, checked and reviewed like any other, and the draft records when it reached the books.

## User stories

- As a member of the rules committee, I want an approved draft to become a proposal in one step, so that what goes into the book is exactly what was approved.
- As a member of the Labyrinthe Club, I want to see which release an approved rule first appears in, so that I know when it takes effect.

## Business rules

1. Only an approved draft rule can be integrated, and only its approved revision.
2. Integrating it makes a proposal that adds or changes its wording in every book the draft names; the proposal links back to the draft.
3. The proposal is previewed, checked and reviewed like any other; its highlighted changes show the draft's wording as new.
4. When the proposal is accepted, the draft is marked integrated, and records the release it first appears in once that release is published.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::draft_rules::approval`](approval.md): Status and approval (planned: Draft rules and review documents)
- [`labyrinthe::books::review`](../review/README.md): Change review
- [`labyrinthe::books::releases`](../releases/README.md): Releases

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
