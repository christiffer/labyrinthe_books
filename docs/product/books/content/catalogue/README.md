---
fqn: labyrinthe::books::content::catalogue
title: Book catalogue
status: existing
order: [groups]
uses: []
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Book catalogue

`labyrinthe::books::content::catalogue`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::content`](../README.md) |
| Sub-features | [`labyrinthe::books::content::catalogue::groups`](groups.md) |

## Overview

The list of books, in reading order, and for each one its title, cover, source rulebook and chapters. The books are sorted into groups of books that belong together, and the groups set the reading order.

## User stories

- As a player, I want the books listed in a sensible order, so that I know where to start and which books belong together.
- As a contributor, I want to add a book by describing it, so that it appears in print and online without extra work.

## Business rules

1. Every book appears in the catalogue exactly once, in one group; a book missing from it is an error, not a silent omission.
2. A book added to the catalogue appears in print and on the web site with no further work.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::print`](../../print/README.md): Printed books
- [`labyrinthe::books::print::cover`](../../print/cover.md): Cover
- [`labyrinthe::books::site`](../../site/README.md): Web site
- [`labyrinthe::books::site::navigation`](../../site/navigation.md): Navigation
- [`labyrinthe::books::chat::browsing`](../../chat/browsing.md): Browsing the books (planned: Rules in chat)
- [`labyrinthe::books::conversion::new_book`](../../conversion/new_book.md): Starting a book
- [`labyrinthe::books::conversion::transcription`](../../conversion/transcription.md): Transcription
