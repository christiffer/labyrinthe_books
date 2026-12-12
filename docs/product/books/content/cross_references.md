---
fqn: labyrinthe::books::content::cross_references
title: Cross-references
status: existing
uses: []
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Cross-references

`labyrinthe::books::content::cross_references`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::content`](README.md) |

## Overview

Wherever the rules say "see Stackable Glyphs", the reader can follow it: a page number in the printed book, a link on the web site, within a book or across books.

## User stories

- As a reader, I want "see Stackable Glyphs" to take me to it, so that I can follow the rules across sections and books.

## Business rules

1. Every heading, spell and ability can be pointed at by its name.
2. A reference to something that doesn't exist is an error, so that a renamed section can't leave dead pointers.
3. In print, a reference within the book shows the page; one to another book reads as plain text.
4. A reference to a book not converted yet is plain text until that book arrives, then becomes a link.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::content::writing`](writing.md): Plain-text writing
- [`labyrinthe::books::content::shared_content`](shared_content.md): Shared content
- [`labyrinthe::books::presentation::entry_layouts`](../presentation/entry_layouts.md): Entry layouts
- [`labyrinthe::books::print`](../print/README.md): Printed books
- [`labyrinthe::books::site`](../site/README.md): Web site
- [`labyrinthe::books::review::checks`](../review/checks.md): Automatic checks
