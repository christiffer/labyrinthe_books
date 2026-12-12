# Unit markers

`labyrinthe::books::site::pages::unit_markers`

| | |
| --- | --- |
| Status | Planned · Suggestions |
| Parent | [`labyrinthe::books::site::pages`](README.md) |

## Overview

In the site's HTML (not the PDF), each editable block carries the address of its unit (`data-unit="…"`) and each entry its slug, so that the page knows what can be edited where.

## User stories

- As the "Suggest an edit" feature, I want to know which unit a paragraph came from, so that I open the editor on the right text.

## Business rules

1. Markers are attributes only: they change nothing visible, and the PDF build is untouched.
2. Only units in the content index are marked; a block with no unit gets no marker.
3. The pages must still build, and be complete, with no gateway running.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::index::units`](../../content/index/units/README.md): Units

## Depends on

Features that must be delivered before it can be.

- [`labyrinthe::books::content::index`](../../content/index/README.md): Content index

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::site::suggest_edit`](../suggest_edit/README.md): Suggest an edit
- [`labyrinthe::books::site::suggest_edit::entry_points`](../suggest_edit/entry_points.md): Entry points
- [`labyrinthe::books::word`](../../word/README.md): Word round trip
- [`labyrinthe::books::word::export::anchors`](../../word/export/anchors.md): Anchors
