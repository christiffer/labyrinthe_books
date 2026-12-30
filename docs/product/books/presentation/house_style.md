---
fqn: labyrinthe::books::presentation::house_style
title: House style
status: existing
uses: []
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# House style

`labyrinthe::books::presentation::house_style`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::presentation`](README.md) |

## Overview

The Labyrinthe look, taken from the Cities and Wilds rulebook: its colours, its typefaces, and the way a printed page and a web page are laid out. These rules are the design; the books and the site follow them.

## User stories

- As a reader, I want the books to look like Labyrinthe rulebooks, so that they feel like the game's own.

## Business rules

1. Print and web share one style, so a change to it changes both.
2. Red, Cities and Wilds' dark red (#951e12), is the colour of headings, chapter and entry titles, the cover title and notes such as an entry's prerequisites. Table header rows are tinted with a pale shade of it.
3. Text is black on white. Secondary text, such as the edition and the running header, is grey, and so are table lines.
4. Blue marks changes in a book with its changes highlighted, and text an original rulebook prints in blue to show it was kept from an older edition. Red never marks a change, since it is the headings' colour.
5. Text is set in Alegreya, at 12 point in print, ragged right rather than justified.
6. Chapter and entry titles are set in Germania One, in capitals and small capitals: the nearest free typeface to the original's Prince of Darkness.
7. A printed book is A4. Every page after the cover shows the book's title in small capitals at the top right and the page number at the bottom centre.
8. The cover shows the Labyrinthe logo, the cover art and the title, and the edition and date.
9. On the web site, text sits in one centred column of comfortable reading width, and tables scroll sideways on a narrow screen rather than shrink.
10. On a dark screen the site turns dark, and the red is lightened so it stays readable.
11. Only typefaces and images the project is free to share are used.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::presentation::entry_layouts`](entry_layouts.md): Entry layouts
- [`labyrinthe::books::print::cover`](../print/cover.md): Cover
