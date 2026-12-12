# Site pages

`labyrinthe::books::site::pages`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::site`](README.md) |

## Overview

The HTML pages: an index of books, a page per book and per chapter, with a sidebar and chapter contents.

## User stories

- As a reader, I want to move between books and chapters easily, so that I can find a rule.

## Business rules

None beyond its parent's.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::build::toolchain`](../build/toolchain.md): Toolchain

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::content::index::publish`](../content/index/publish.md): Index publishing
- [`labyrinthe::books::site::main_edition`](main_edition.md): Upcoming edition site
- [`labyrinthe::books::ci::check`](../ci/check.md): Check
- [`labyrinthe::books::word::export::render`](../word/export/render.md): Render
