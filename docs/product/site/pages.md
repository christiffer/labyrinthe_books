# Site pages

`labyrinthe::books::site::pages`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::site`](README.md) |

## Overview

The HTML pages: an index of books, a page per book (cover, PDF link, chapters) and per chapter, with a sidebar of books, chapters and sections, and each chapter's contents (#111). `--serve` and `--watch` preview it locally.

## User stories

- As a reader, I want to move between books and chapters easily, so that I can find a rule.

## Business rules

1. A new book appears on the site without changes to the site.
2. Content HTML export can't lay out fails a strict build; it's drawn as an SVG for the site instead, without changing the PDF.
3. Every reference in every book is checked when the site builds.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::build::toolchain`](../build/toolchain.md): Toolchain
- [`labyrinthe::books::content::books`](../content/books.md): Book definition
- [`labyrinthe::books::layout::components`](../layout/components.md): Components
- [`labyrinthe::books::content::prose`](../content/prose.md): Markdown prose
- [`labyrinthe::books::content::references`](../content/references.md): References
- [`labyrinthe::books::build::cover`](../build/cover.md): Cover
- [`labyrinthe::books::build::pdf`](../build/pdf.md): PDF build

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::site::search`](search.md): Site search
- [`labyrinthe::books::site::page_weight`](page_weight.md): Page weight
- [`labyrinthe::books::ci::check`](../ci/check.md): Check
- [`labyrinthe::books::ci::release`](../ci/release.md): Release
