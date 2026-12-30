---
fqn: labyrinthe::books::print::cover
title: Cover
status: existing
uses:
  - labyrinthe::books::content::catalogue
  - labyrinthe::books::presentation::house_style
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Cover

`labyrinthe::books::print::cover`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::print`](README.md) |

## Overview

A book's first page: its cover art, its title, the Labyrinthe logo, and the edition and date.

## User stories

- As a reader, I want to tell a book and its edition from its cover, so that I know I have the current rules.

## Business rules

1. The cover always shows the edition and date of the release it belongs to.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::catalogue`](../content/catalogue/README.md): Book catalogue
- [`labyrinthe::books::presentation::house_style`](../presentation/house_style.md): House style

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::site::navigation`](../site/navigation.md): Navigation
- [`labyrinthe::books::conversion::new_book`](../conversion/new_book.md): Starting a book
