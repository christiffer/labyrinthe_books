---
fqn: labyrinthe::books::content::entries::order
title: Entry order
status: existing
uses: []
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Entry order

`labyrinthe::books::content::entries::order`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::content::entries`](README.md) |

## Overview

The entries of a list (the classes of a book, the spells of a school, the tables of a chapter) come in order without anyone arranging them: by name, or in an order set for that list.

## User stories

- As a contributor, I want a new entry to take its place in the list, so that I don't have to rearrange the chapter.
- As a member of the rules committee, I want a list printed in the order the original rulebook uses, where it matters, so that the books read as players know them.

## Business rules

1. By default a list is in order of name, with numbers in order of value: Table 2 comes before Table 10.
2. A list can set its own order instead, and that order must name every entry in the list exactly once.
3. An entry missing from a list's own order, or named there but not in the list, is an error, so that a new or removed entry can't be skipped silently.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
