---
fqn: labyrinthe::books::site::navigation
title: Navigation
status: existing
uses:
  - labyrinthe::books::print::cover
  - labyrinthe::books::content::catalogue::groups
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
- As a reader, I want the list of books split into its groups, so that I can find the book I want without reading the whole list.

## Business rules

1. From any page the reader can reach any book, and any section of the chapter they are reading.
2. The books are listed under their groups, in the catalogue's order, on the home page and beside every page.
3. The group of the book being read is always shown open.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::print::cover`](../print/cover.md): Cover
- [`labyrinthe::books::content::catalogue::groups`](../content/catalogue/groups.md): Book groups

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::site::search`](search.md): Search
