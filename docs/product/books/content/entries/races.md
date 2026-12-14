---
fqn: labyrinthe::books::content::entries::races
title: Races
status: existing
uses:
  - labyrinthe::books::content::shared_content
  - labyrinthe::books::content::entries::post_8th_abilities
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Races

`labyrinthe::books::content::entries::races`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::content::entries`](README.md) |

## Overview

A race or multi-race is kept as one entry: its background, its description, the alignments it allows, what it gains at each level, which classes may take which of its options, and its tribal tables after 8th level.

## User stories

- As a player, I want each race's levels and post-8th tables laid out alike, so that I can weigh one race against another.
- As a member of the rules committee, I want a race's background kept apart from its rules, so that a book about a land can print its peoples' background without repeating their rules.

## Business rules

1. Where the source gives them, a race keeps its allowed alignments and its life as values.
2. A race's levels may give something different in each season (the Seasonal Elves), kept per season, not merged into one text.
3. Which classes may take which race options is a table, with the same options for every class.
4. A tribal table has a title and, where it needs one, the points to spend before it can be bought from. Its abilities are post-8th abilities.
5. The background is setting, not rules, and is printed before the description.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::shared_content`](../shared_content.md): Shared content
- [`labyrinthe::books::content::entries::post_8th_abilities`](post_8th_abilities.md): Post-8th abilities

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
