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

The Labyrinthe look, taken from the Cities and Wilds rulebook: its red headings, its text and title lettering, the logo.

## User stories

- As a reader, I want the books to look like Labyrinthe rulebooks, so that they feel like the game's own.

## Business rules

1. Print and web share one style, so a change to it changes both.
2. Only lettering and images the project is free to share are used.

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
