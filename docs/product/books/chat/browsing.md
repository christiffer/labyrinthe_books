---
fqn: labyrinthe::books::chat::browsing
title: Browsing the books
status: planned
milestone: rules_in_chat
uses:
  - labyrinthe::books::content::catalogue
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Browsing the books

`labyrinthe::books::chat::browsing`

| | |
| --- | --- |
| Status | Planned · Rules in chat |
| Parent | [`labyrinthe::books::chat`](README.md) |

## Overview

The assistant can list the books and the chapters and sections of each, to tell a player what a book covers or to find their way to a section.

## User stories

- As a player new to the game, I want the assistant to tell me what each book covers, so that I know where to look.

## Business rules

1. The books come in the catalogue's order.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::catalogue`](../content/catalogue/README.md): Book catalogue

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
