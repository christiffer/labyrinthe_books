---
fqn: labyrinthe::books::site::navigation
title: Navigation
status: existing
uses:
  - labyrinthe::books::content::catalogue
  - labyrinthe::books::content::catalogue::groups
  - labyrinthe::books::print::cover
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Navigation

`labyrinthe::books::site::navigation`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::site`](README.md) |

## Overview

A list of the books under the names of their groups, a page per book with its cover, its download and its chapters, and a page per chapter with its sections, always within reach, on a phone too.

## User stories

- As a reader, I want to move between books and chapters easily, so that I can find a rule.
- As a reader, I want to see the books in their groups, such as the class books or the source books, so that I can find the book I need.

## Business rules

1. From any page the reader can reach any book, and any section of the chapter they are reading.
2. The list of books on every page, and the covers on the front page, show the books under their group's name, in the catalogue's order.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::catalogue`](../content/catalogue/README.md): Book catalogue
- [`labyrinthe::books::content::catalogue::groups`](../content/catalogue/groups.md): Book groups
- [`labyrinthe::books::print::cover`](../print/cover.md): Cover

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::site::search`](search.md): Search
