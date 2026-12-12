# Theme

`labyrinthe::books::layout::theme`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::layout`](README.md) |

## Overview

`books/lib/theme.typ`: the Labyrinthe look from the Cities and Wilds rulebook (#93): the red accent, Alegreya text and Germania One display titles, with the fonts shipped in `books/lib/fonts/`. `books/site.typ` writes it out as the site's `theme.css`.

## User stories

- As a reader, I want the books to look like Labyrinthe rulebooks, so that they feel like the game's own.

## Business rules

1. Every colour and font comes from the theme, so one change restyles the PDFs and the site together.
2. The fonts are OFL files in the repository.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::layout::components`](components.md): Components
- [`labyrinthe::books::build::cover`](../build/cover.md): Cover
