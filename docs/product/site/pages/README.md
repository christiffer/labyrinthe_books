# Site pages

`labyrinthe::books::site::pages`

| | |
| --- | --- |
| Status | Existing · changes planned in Suggestions · changes planned in Word round trip |
| Parent | [`labyrinthe::books::site`](../README.md) |
| Sub-features | [`labyrinthe::books::site::pages::unit_markers`](unit_markers.md) |

## Overview

The HTML pages: an index of books, a page per book and per chapter, with a sidebar and chapter contents.

## User stories

- As a reader, I want to move between books and chapters easily, so that I can find a rule.

## Business rules

1. *Planned in Suggestions:* Pages carry unit markers and "Suggest an edit" links; they still build, complete, with no gateway running.
2. *Planned in Word round trip:* Book and chapter pages link "Edit in Word".

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::build::toolchain`](../../build/toolchain/README.md): Toolchain
- [`labyrinthe::books::word::export::download`](../../word/export/download.md): Download. Planned in Word round trip.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::ci::check`](../../ci/check.md): Check
- [`labyrinthe::books::content::index::publish`](../../content/index/publish.md): Index publishing
- [`labyrinthe::books::word::export::render`](../../word/export/render.md): Render
