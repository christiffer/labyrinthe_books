---
fqn: labyrinthe::books::review::documents::collated
title: Collated draft
status: planned
milestone: draft_rules
uses:
  - labyrinthe::books::review::highlighted_changes
  - labyrinthe::books::content::shared_content
depends_on:
  - labyrinthe::books::review::documents::one_page
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Collated draft

`labyrinthe::books::review::documents::collated`

| | |
| --- | --- |
| Status | Planned · Draft rules and review documents |
| Parent | [`labyrinthe::books::review::documents`](README.md) |

## Overview

Every night the rules committee gets the books as they would be with everything under review in place: each book with its suggested changes applied and marked as in highlighted changes, and a New Rules book of the draft rules under review, in the order of the books they would join.

## User stories

- As a member of the Labyrinthe Club, I want to read all the changes under consideration in the books themselves, so that I see how they fit together.
- As a member of the rules committee, I want a fresh collated draft each morning, so that a meeting always works from the current state.

## Business rules

1. It is made every night that something under review, or the books, has changed.
2. Each book shows every suggested change under review for it, marked as in highlighted changes; a change to shared text is shown in every book that prints it.
3. The New Rules book shows every draft rule under review, under the book it would join, with its status and revision.
4. Each change is labelled with its request or draft rule, so that a reader can find where it is discussed.
5. When two changes under review change the same words, the one marked first is shown and the other is listed as not shown, with its link. A suggestion that no longer fits the current books is listed the same way. No change under review is left out silently.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::review::highlighted_changes`](../highlighted_changes.md): Highlighted changes
- [`labyrinthe::books::content::shared_content`](../../content/shared_content.md): Shared content

## Depends on

Features that must be delivered before it can be.

- [`labyrinthe::books::review::documents::one_page`](one_page.md): One-page summary (planned: Draft rules and review documents)

## Used by

Features that use or depend on this one.

None.
