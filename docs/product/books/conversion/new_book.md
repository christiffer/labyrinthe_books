---
fqn: labyrinthe::books::conversion::new_book
title: Starting a book
status: existing
uses:
  - labyrinthe::books::content::catalogue
  - labyrinthe::books::content::catalogue::groups
  - labyrinthe::books::print::cover
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Starting a book

`labyrinthe::books::conversion::new_book`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::conversion`](README.md) |

## Overview

A new book is started from its original: it gets its title, its cover taken from the original's, and its place in the catalogue, and can be printed and read online from the start.

## User stories

- As a contributor, I want a new book set up in one step, so that conversion starts from a book that already works.

## Business rules

1. A new book is added at the end of the catalogue's last group, and moved to its group and its place in a series by hand.
2. An original with no usable cover gets a typeset one.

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

None.
