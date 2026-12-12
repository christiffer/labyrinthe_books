---
fqn: labyrinthe::books::presentation::entry_layouts
title: Entry layouts
status: existing
uses:
  - labyrinthe::books::content::entries
  - labyrinthe::books::content::writing
  - labyrinthe::books::content::cross_references
  - labyrinthe::books::presentation::house_style
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Entry layouts

`labyrinthe::books::presentation::entry_layouts`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::presentation`](README.md) |

## Overview

Each kind of entry (class, race, spell, ability table, building, guild…) has one layout, used wherever that kind of entry appears.

## User stories

- As a member of the rules committee, I want an entry's layout set once for its kind, so that every class or spell in every book reads the same way.

## Business rules

1. Every entry of a kind is laid out the same way, in every book.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::entries`](../content/entries/README.md): Structured entries
- [`labyrinthe::books::content::writing`](../content/writing.md): Plain-text writing
- [`labyrinthe::books::content::cross_references`](../content/cross_references/README.md): Cross-references
- [`labyrinthe::books::presentation::house_style`](house_style.md): House style

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::print`](../print/README.md): Printed books
- [`labyrinthe::books::site`](../site/README.md): Web site
