---
fqn: labyrinthe::books::review::preview
title: Preview
status: existing
planned_changes: [suggestions]
uses:
  - labyrinthe::books::review::checks
  - labyrinthe::books::review::highlighted_changes
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Preview

`labyrinthe::books::review::preview`

| | |
| --- | --- |
| Status | Existing · changes planned in Suggestions |
| Parent | [`labyrinthe::books::review`](README.md) |

## Overview

Each proposal says which books and pages it changes, with each changed book and its highlighted changes one click away, and the preview stays current as the proposal is revised.

## User stories

- As a reviewer, I want to see which pages a proposal changes, so that I can review the result.
- As a contributor, I want to confirm that a tidy-up changes nothing on the page, so that it can't change the rules by accident.

## Business rules

1. The preview always reflects the latest version of the proposal.
2. A change to how changes are marked previews every book, so that nothing is hidden.
3. *Planned in Suggestions:* A proposal's preview opens without an account, so that a contributor can follow their suggestion.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::review::checks`](checks.md): Automatic checks
- [`labyrinthe::books::review::highlighted_changes`](highlighted_changes.md): Highlighted changes

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::suggestions::becoming_a_proposal`](../suggestions/becoming_a_proposal.md): Becoming a proposal (planned: Suggestions)
