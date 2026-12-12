# Cover

`labyrinthe::books::build::cover`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::build`](README.md) |

## Overview

A book's first page: its cover art above the title (or, with `cover_background: true`, behind the logo and title), the Labyrinthe logo, and the edition and date.

## User stories

- As a reader, I want to tell a book and its edition from its cover, so that I know I have the current rules.

## Business rules

1. The edition and date on the cover are those of the build.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::books`](../content/books.md): Book definition
- [`labyrinthe::books::layout::theme`](../layout/theme.md): Theme

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::build::pdf`](pdf.md): PDF build
- [`labyrinthe::books::site::pages`](../site/pages.md): Site pages
- [`labyrinthe::books::site::page_weight`](../site/page_weight.md): Page weight
- [`labyrinthe::books::conversion::new_book`](../conversion/new_book.md): New book
