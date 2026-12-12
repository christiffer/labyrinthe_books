# Book index

`labyrinthe::books::build::book_index`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::build`](README.md) |

## Overview

`book-index()`: the PDF's index chapter (in-dexter): the entries the components index under their titles (classes, powers, post-8th abilities under their title or `index` term).

## User stories

- As a player at the table, I want an index, so that I can find a rule in a printed book.

## Business rules

1. in-dexter is imported only through `books/lib/index.typ`, which pins its version.
2. The index is PDF only; the site has search instead.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::build::pdf`](pdf.md): PDF build
