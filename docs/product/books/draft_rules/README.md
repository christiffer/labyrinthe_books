---
fqn: labyrinthe::books::draft_rules
title: Draft rules
status: planned
milestone: draft_rules
order: [drafting, approval, integration]
uses:
  - labyrinthe::books::review::documents
depends_on:
  - labyrinthe::books::content::entries
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Draft rules

`labyrinthe::books::draft_rules`

| | |
| --- | --- |
| Status | Planned · Draft rules and review documents |
| Parent | [`labyrinthe::books`](../README.md) |
| Sub-features | [`labyrinthe::books::draft_rules::drafting`](drafting.md)<br>[`labyrinthe::books::draft_rules::approval`](approval.md)<br>[`labyrinthe::books::draft_rules::integration`](integration.md) |

## Overview

New rules, and changes to the rules that go beyond a passage's wording (a new race, a table of abilities, an amendment, a clarification or a removal), are drafted by the rules committee before the Club approves them. Each is a draft rule on the committee's list of work: written in the form of the book it would join, with its status, its revisions and its approval kept with it, so that it can be shared for review while it is a draft and joins its book without being written again once it is approved.

## User stories

- As a member of the rules committee, I want each new rule kept as one draft with its status and history, so that I never have to keep a register up to date by hand.
- As a member of the Labyrinthe Club, I want to read a draft rule as it would print, so that I approve exactly what players will read.
- As a player, I want to know that a draft rule isn't a rule yet, so that I don't play by it before it is approved.

## Business rules

1. Only the rules committee drafts rules; players suggest changes and report problems through Suggestions.
2. A draft rule is never part of the rules until it is approved, integrated into its book and released.
3. Every place a draft rule is shown says it is not approved.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::review::documents`](../review/documents/README.md): Review documents (planned: Draft rules and review documents)

## Depends on

Features that must be delivered before it can be.

- [`labyrinthe::books::content::entries`](../content/entries/README.md): Structured entries

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::review::documents`](../review/documents/README.md): Review documents (planned: Draft rules and review documents)
