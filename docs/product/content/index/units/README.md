# Units

`labyrinthe::books::content::index::units`

| | |
| --- | --- |
| Status | Planned · Phase 1 · Foundations |
| Parent | [`labyrinthe::books::content::index`](../README.md) |
| Sub-features | [`labyrinthe::books::content::index::units::data_fields`](data_fields.md)<br>[`labyrinthe::books::content::index::units::markdown_sections`](markdown_sections.md)<br>[`labyrinthe::books::content::index::units::chapter_prose`](chapter_prose.md) |

## Overview

A unit is the smallest piece of source that can be edited on its own: one field of a data file, or one section of a Markdown text file. Each has a stable address and a hash of its current source text.

## User stories

- As an edit channel, I want to say exactly which piece of source I am changing and what it said when I read it, so that a change lands in the right place and a stale edit is caught.

## Business rules

1. Every unit has `address`, `kind`, `source` (its current source text, Markdown or a scalar), `hash` (SHA-256 of `source`) and `rendered_in` (every book that prints it, owner first).
2. A unit in a shared file is one unit, listed under every book that includes it.
3. An include line (`<!-- include: … -->`) is never a unit; the included text is a unit of its owner's file.
4. Generated files, Typst code and `book.yaml` have no units.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::content::index::entries`](../entries.md): Entries
- [`labyrinthe::books::site::unit_markers`](../../../site/unit_markers.md): Unit markers
- [`labyrinthe::books::gateway::proposals::validate::scope`](../../../gateway/proposals/validate/scope.md): Scope check
- [`labyrinthe::books::gateway::proposals::staleness`](../../../gateway/proposals/staleness.md): Staleness
- [`labyrinthe::books::mcp::read::get_entry`](../../../mcp/read/get_entry.md): get_entry
- [`labyrinthe::books::word::export::anchors`](../../../word/export/anchors.md): Anchors
