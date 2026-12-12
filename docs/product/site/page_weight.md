# Page weight

`labyrinthe::books::site::page_weight`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::site`](README.md) |

## Overview

`scripts/site.sh` replaces the full-size covers and fonts with WebP covers at three widths (a `srcset`) and WOFF2 fonts, and loads the search script with `defer` (#172).

## User stories

- As a reader on a phone, I want pages to load quickly, so that I can look a rule up mid-game.

## Business rules

1. `--watch` serves the originals.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::site::pages`](pages.md): Site pages
- [`labyrinthe::books::build::cover`](../build/cover.md): Cover
- [`labyrinthe::books::build::toolchain`](../build/toolchain.md): Toolchain

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::ci::check`](../ci/check.md): Check
- [`labyrinthe::books::ci::release`](../ci/release.md): Release
