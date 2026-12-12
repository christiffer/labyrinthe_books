# Book definition

`labyrinthe::books::content::books`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::content`](README.md) |

## Overview

A book is a folder `books/<book>/` with a `book.yaml` (title, cover, `cover_background`, source rulebook, chapter order) and a `main.typ` that renders it. `books/_order.yaml` lists the books in the order the site and a full build use.

## User stories

- As a maintainer, I want a book described in one file, so that the PDF, the site and CI find a new book without code changes.

## Business rules

1. `books/_order.yaml` names every book folder exactly once; a missing or unknown book fails every build.
2. `book.yaml` is validated against `book.schema.json`.
3. `index` in a book's chapter list places the index chapter.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::schemas`](schemas.md): Schemas

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::build::pdf`](../build/pdf.md): PDF build
- [`labyrinthe::books::build::cover`](../build/cover.md): Cover
- [`labyrinthe::books::site::pages`](../site/pages.md): Site pages
- [`labyrinthe::books::conversion::new_book`](../conversion/new_book.md): New book
- [`labyrinthe::books::conversion::source_text`](../conversion/source_text.md): Source text
