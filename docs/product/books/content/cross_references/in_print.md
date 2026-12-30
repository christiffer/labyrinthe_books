---
fqn: labyrinthe::books::content::cross_references::in_print
title: References in print
status: existing
uses: []
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# References in print

`labyrinthe::books::content::cross_references::in_print`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::content::cross_references`](README.md) |

## Overview

In a printed book, a reference to another part of the same book is followed by its page number: "see *Stackable Glyphs* (p. 23)".

## User stories

- As a player with a printed book, I want a reference to tell me the page, so that I can turn to it.
- As a player reading a PDF, I want a reference to another book to open that rule, so that I don't have to find the book and search it.

## Business rules

1. A reference within the book shows the page of what it points at, and the page is always right for that edition.
2. A reference to another book reads as plain text on paper. In the PDF it is a link, which opens what it points at on the web site.
3. The web site shows the latest edition. If that doesn't have what the reference points at, the link opens the other book instead.
4. The writer never types a page number; the book fills it in.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::print`](../../print/README.md): Printed books
