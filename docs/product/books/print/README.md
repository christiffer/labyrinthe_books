---
fqn: labyrinthe::books::print
title: Printed books
status: existing
order: [cover, index]
uses:
  - labyrinthe::books::content::catalogue
  - labyrinthe::books::presentation::entry_layouts
  - labyrinthe::books::content::writing
  - labyrinthe::books::content::cross_references::in_print
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Printed books

`labyrinthe::books::print`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books`](../README.md) |
| Sub-features | [`labyrinthe::books::print::cover`](cover.md)<br>[`labyrinthe::books::print::index`](index.md) |

## Overview

Each book as a PDF to download, print and read offline, with its cover, contents and index.

## User stories

- As a player, I want a printable book, so that I can read it offline and at the table.
- As a member of the rules committee, I want a book made by anyone to be identical to the one we release, so that a preview shows exactly what will be published.

## Business rules

1. A book made from the same sources is identical wherever it is made.
2. A book that can't be made cleanly is an error, not a book with gaps.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::catalogue`](../content/catalogue.md): Book catalogue
- [`labyrinthe::books::presentation::entry_layouts`](../presentation/entry_layouts.md): Entry layouts
- [`labyrinthe::books::content::writing`](../content/writing.md): Plain-text writing
- [`labyrinthe::books::content::cross_references::in_print`](../content/cross_references/in_print.md): References in print

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::site`](../site/README.md): Web site
- [`labyrinthe::books::chat::reading`](../chat/reading.md): Reading an entry (planned: Rules in chat)
- [`labyrinthe::books::review::checks`](../review/checks.md): Automatic checks
- [`labyrinthe::books::review::highlighted_changes`](../review/highlighted_changes.md): Highlighted changes
- [`labyrinthe::books::suggestions::in_word::download`](../suggestions/in_word/download.md): Downloading a book (planned: Suggesting in Word)
- [`labyrinthe::books::releases`](../releases/README.md): Releases
- [`labyrinthe::books::conversion::proofreading`](../conversion/proofreading.md): Proofreading
