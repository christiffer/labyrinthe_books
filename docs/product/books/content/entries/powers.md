---
fqn: labyrinthe::books::content::entries::powers
title: Powers
status: existing
uses:
  - labyrinthe::books::content::shared_content
  - labyrinthe::books::content::cross_references
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Powers

`labyrinthe::books::content::entries::powers`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::content::entries`](README.md) |

## Overview

Spells, miracles, neuronic abilities and evocations are kept as powers: a title, the stats the source prints (Range, TBLP, Duration, Immunities…) and a description.

## User stories

- As a player, I want every power's stats in the same place, so that I can find a spell's range or duration mid-game.
- As a member of the rules committee, I want a power that two books print written once, so that a church's miracle can't say one thing in one book and another elsewhere.
- As a reader, I want to follow a reference to a power by name, so that "as per the Incineration spell" takes me to it.

## Business rules

1. A power's stats are kept in the order and with the names the source prints; a stat printed without a value keeps its place.
2. Every power can be referred to by its title, or by a name of its own where two powers share a title.
3. A power that two books print in full can be written once, in the book it belongs to, and included by the other; copies that still differ between books are merged as content changes.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::shared_content`](../shared_content.md): Shared content
- [`labyrinthe::books::content::cross_references`](../cross_references/README.md): Cross-references

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::content::entries::guilds`](guilds.md): Guilds, churches and factions
