---
fqn: labyrinthe::books::suggestions::in_word::download
title: Downloading a book
status: planned
milestone: word
uses:
  - labyrinthe::books::site
  - labyrinthe::books::print
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Downloading a book

`labyrinthe::books::suggestions::in_word::download`

| | |
| --- | --- |
| Status | Planned · Suggesting in Word |
| Parent | [`labyrinthe::books::suggestions::in_word`](README.md) |

## Overview

Each book can be downloaded as a Word document that looks like the book, from its page on the site. The text a suggestion can change is open for editing; the rest is locked.

## User stories

- As a contributor, I want the document to look like the book, so that I can find my way around it.

## Business rules

1. The document is made from the books as they stand when it is downloaded.
2. Only text a suggestion can change is editable; headings, tables of contents and layout are locked.
3. Track Changes is on when the document is opened.
4. Downloading needs no account.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::site`](../../site/README.md): Web site
- [`labyrinthe::books::print`](../../print/README.md): Printed books

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
