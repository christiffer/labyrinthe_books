# Markdown section units

`labyrinthe::books::content::index::units::markdown_sections`

| | |
| --- | --- |
| Status | Planned · Phase 1 · Foundations |
| Parent | [`labyrinthe::books::content::index::units`](README.md) |

## Overview

A Markdown text file (`books/<book>/text/*.md`) is split at its headings; each section is a unit: `books/en-garde/text/combat.md#cold-rage-skill`, and `#_preamble` for text before the first heading.

## User stories

- As a contributor, I want to edit the paragraph about one skill, so that my change doesn't touch the whole chapter text.

## Business rules

1. A section runs from after its heading line to the next heading of any level.
2. The heading text itself is its own `scalar` unit (`#cold-rage-skill/heading`), marked `renames_target`.
3. Section addresses use the heading's slug or its explicit id.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
