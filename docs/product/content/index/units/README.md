# Units

`labyrinthe::books::content::index::units`

| | |
| --- | --- |
| Status | Planned · Suggestions |
| Parent | [`labyrinthe::books::content::index`](../README.md) |
| Sub-features | [`labyrinthe::books::content::index::units::data_fields`](data_fields.md)<br>[`labyrinthe::books::content::index::units::markdown_sections`](markdown_sections.md) |

## Overview

A unit is the smallest piece of source that can be edited on its own: one field of a data file, or one section of a Markdown text file. Each has a stable address.

## User stories

- As an edit channel, I want to say exactly which piece of source I am changing, so that a change lands in the right place.

## Business rules

1. Every unit has `address`, `kind`, `source` (its current source text, Markdown or a scalar) and `rendered_in` (every book that prints it, owner first).
2. Each entry lists the units it is made of (`units`). An entry with none, such as prose written directly in a Typst chapter, can be reported but not edited.
3. A unit in a shared file is one unit, listed under every book that includes it.
4. An include line (`<!-- include: … -->`) is never a unit; the included text is a unit of its owner's file.
5. Generated files, Typst chapters (code and the prose written in them) and `book.yaml` have no units.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::index::entries`](../entries.md): Entries

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::site::unit_markers`](../../../site/unit_markers.md): Unit markers
- [`labyrinthe::books::gateway::proposals`](../../../gateway/proposals/README.md): Proposals
- [`labyrinthe::books::gateway::proposals::validate::scope`](../../../gateway/proposals/validate/scope.md): Scope check
- [`labyrinthe::books::mcp::write::get_editable_units`](../../../mcp/write/get_editable_units.md): get_editable_units
- [`labyrinthe::books::word::export::anchors`](../../../word/export/anchors.md): Anchors
