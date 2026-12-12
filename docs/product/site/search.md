# Site search

`labyrinthe::books::site::search`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::site`](README.md) |

## Overview

Pagefind full-text search over the site, in place of the PDF's index.

## User stories

- As a reader, I want to search every book at once, so that I find a rule without knowing which book it is in.

## Business rules

1. Search works only when the site is served (`--serve`, GitHub Pages), not opened as files.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::site::pages`](pages.md): Site pages
- [`labyrinthe::books::build::toolchain`](../build/toolchain.md): Toolchain

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::ci::check`](../ci/check.md): Check
- [`labyrinthe::books::ci::release`](../ci/release.md): Release
