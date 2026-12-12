---
fqn: labyrinthe::books::architecture::audit
title: Architecture audit
status: existing
uses:
  - labyrinthe::books::architecture::feature_pages
  - labyrinthe::books::architecture::feature_map
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Architecture audit

`labyrinthe::books::architecture::audit`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::architecture`](README.md) |

## Overview

Every proposed change to the architecture is checked: every page is where its name says, every feature it mentions exists, the links are up to date, and the stories and rules keep their form.

## User stories

- As a member of the rules committee, I want an inconsistent architecture caught before it is accepted, so that I can trust what it says.
- As a contributor, I want to know exactly what is wrong with a page, so that I can fix it without a review round.

## Business rules

1. A proposal whose architecture fails the audit can't be accepted.
2. Every problem the audit finds names the page it is on.
3. The audit a contributor runs is the same as the project's.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::architecture::feature_pages`](feature_pages.md): Feature pages
- [`labyrinthe::books::architecture::feature_map`](feature_map.md): Feature map

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::review::checks`](../review/checks.md): Automatic checks
