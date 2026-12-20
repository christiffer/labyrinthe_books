---
fqn: labyrinthe::books::content::entries
title: Structured entries
status: existing
order: [order, classes, races, powers, post_8th_abilities, guilds, statuses, cost_tables]
uses:
  - labyrinthe::books::content::validation
  - labyrinthe::books::content::writing
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Structured entries

`labyrinthe::books::content::entries`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::content`](../README.md) |
| Sub-features | [`labyrinthe::books::content::entries::order`](order.md)<br>[`labyrinthe::books::content::entries::classes`](classes.md)<br>[`labyrinthe::books::content::entries::races`](races.md)<br>[`labyrinthe::books::content::entries::powers`](powers.md)<br>[`labyrinthe::books::content::entries::post_8th_abilities`](post_8th_abilities.md)<br>[`labyrinthe::books::content::entries::guilds`](guilds.md)<br>[`labyrinthe::books::content::entries::statuses`](statuses.md)<br>[`labyrinthe::books::content::entries::cost_tables`](cost_tables.md) |

## Overview

Repeated rules such as classes, races, spells and abilities, tables and costs are kept as separate entries with named parts (cost, level, description), rather than as running text. Each list of entries keeps its entries in order on its own (see Entry order). The main kinds of entry have rules of their own, each on its own page.

## User stories

- As a member of the rules committee, I want each class or spell kept on its own, so that a change to one is small and easy to review.
- As a contributor, I want to add an entry to a list without touching the rest of the chapter, so that adding content is simple.

## Business rules

1. One entry holds one class, race, power, ability, guild, status or cost table, or one of the smaller kinds without a page of their own: a feature (an archetype), an entry built up in levels (a Capital Building), a stat block (a building, ship or troop) or a table as printed.
2. A new entry joins its list automatically, in its place in the list's order.
3. Values such as costs and levels are kept as values, not buried in prose, so that they can be checked.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::validation`](../validation.md): Content validation
- [`labyrinthe::books::content::writing`](../writing.md): Plain-text writing

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::presentation::entry_layouts`](../../presentation/entry_layouts.md): Entry layouts
- [`labyrinthe::books::chat::finding`](../../chat/finding.md): Finding rules (planned: Rules in chat)
- [`labyrinthe::books::chat::reading`](../../chat/reading.md): Reading an entry (planned: Rules in chat)
- [`labyrinthe::books::suggestions::what_can_be_changed`](../../suggestions/what_can_be_changed.md): What can be changed (planned: Suggestions)
- [`labyrinthe::books::draft_rules`](../../draft_rules/README.md): Draft rules (planned: Draft rules and review documents)
- [`labyrinthe::books::draft_rules::drafting`](../../draft_rules/drafting.md): Drafting a rule (planned: Draft rules and review documents)
