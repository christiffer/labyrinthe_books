---
fqn: labyrinthe::books::presentation
title: Presentation
status: existing
order: [house_style, entry_layouts]
uses: []
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Presentation

`labyrinthe::books::presentation`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books`](../README.md) |
| Sub-features | [`labyrinthe::books::presentation::house_style`](house_style.md)<br>[`labyrinthe::books::presentation::entry_layouts`](entry_layouts.md) |

## Overview

How the books look, defined once for every book, in print and online.

## User stories

- As a player, I want every book to look and read the same way, so that I find my way in one as in another.

## Business rules

1. Every book shares one look; no book styles itself.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
