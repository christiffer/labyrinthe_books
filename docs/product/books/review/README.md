---
fqn: labyrinthe::books::review
title: Change review
status: existing
planned_changes: [draft_rules]
order: [checks, highlighted_changes, preview, documents]
uses: []
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Change review

`labyrinthe::books::review`

| | |
| --- | --- |
| Status | Existing · changes planned in Draft rules and review documents |
| Parent | [`labyrinthe::books`](../README.md) |
| Sub-features | [`labyrinthe::books::review::checks`](checks.md)<br>[`labyrinthe::books::review::highlighted_changes`](highlighted_changes.md)<br>[`labyrinthe::books::review::preview`](preview.md)<br>[`labyrinthe::books::review::documents`](documents/README.md) |

## Overview

How a proposed change is checked and shown to the rules committee before it is accepted.

## User stories

- As a member of the rules committee, I want every proposal checked and previewed automatically, so that I review rules, not mechanics.

## Business rules

1. No change is accepted until it has passed the checks and its preview is available.
2. *Planned in Draft rules and review documents:* What the rules committee is considering can be shared as documents with the changes in place, before anything is proposed.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::suggestions`](../suggestions/README.md): Suggestions (planned: Suggestions)
- [`labyrinthe::books::draft_rules::integration`](../draft_rules/integration.md): Integrating an approved rule (planned: Draft rules and review documents)
