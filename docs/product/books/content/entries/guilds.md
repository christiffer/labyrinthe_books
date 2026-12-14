---
fqn: labyrinthe::books::content::entries::guilds
title: Guilds, churches and factions
status: existing
uses:
  - labyrinthe::books::content::shared_content
  - labyrinthe::books::content::cross_references
  - labyrinthe::books::content::entries::powers
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Guilds, churches and factions

`labyrinthe::books::content::entries::guilds`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::content::entries`](README.md) |

## Overview

A guild, church or faction is kept as one entry: its officers, then its labelled sections in the source's order (prerequisites, ethos, guild benefits, status tables), with benefit tiers, miracle lists and denominational miracles where it has them.

## User stories

- As a player, I want each guild's prerequisites, ethos and benefits under the same labels, so that I can compare guilds before joining one.
- As a member of the rules committee, I want a church's essentials taken from its faith, so that the guild and the faith can't disagree.
- As a member of the rules committee, I want additions kept from older sources marked as such, so that readers can tell them from the current text.

## Business rules

1. Sections keep the labels and order the source gives them; the labels are not headings, since every guild has the same ones.
2. Guild benefits are a table of tiers named as the source names them (such as Basic, Intermediate, Advanced), each with its benefits and, where the source gives one, its requirement.
3. A church names its faith, whose essentials (the lines under the faith's title, then its prerequisites, restrictions, membership, miracle list, denominational miracle and ethos) print first, with a pointer to the whole faith.
4. A denominational miracle is a power; one another book owns is included, not copied.
5. A guild, a section or a benefit retained from an older source is marked, and printed in the source's colour for it.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::shared_content`](../shared_content.md): Shared content
- [`labyrinthe::books::content::cross_references`](../cross_references/README.md): Cross-references
- [`labyrinthe::books::content::entries::powers`](powers.md): Powers

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
