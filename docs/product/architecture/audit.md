---
fqn: labyrinthe::architecture::audit
title: Architecture audit
status: existing
uses:
  - labyrinthe::architecture::feature_pages
  - labyrinthe::architecture::feature_map
  - labyrinthe::architecture::milestones
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Architecture audit

`labyrinthe::architecture::audit`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::architecture`](README.md) |

## Overview

Every proposed change to the architecture is checked: every page is where its name says, every feature it mentions exists, the links are up to date, the stories and rules keep their form, and planned work is built only on what comes before it.

## User stories

- As a product owner, I want an inconsistent architecture caught before it is accepted, so that I can trust what it says.
- As a contributor, I want to know exactly what is wrong with a page, so that I can fix it without a review round.

## Business rules

1. A proposal whose architecture fails the audit can't be accepted.
2. Every problem the audit finds names the page it is on.
3. The audit a contributor runs is the same as the project's.
4. A feature that relies on work planned for a later milestone than its own, or a planned change not marked on the page it changes, is a problem.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::architecture::feature_pages`](feature_pages.md): Feature pages
- [`labyrinthe::architecture::feature_map`](feature_map.md): Feature map
- [`labyrinthe::architecture::milestones`](milestones.md): Milestones

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::review::checks`](../books/review/checks.md): Automatic checks
