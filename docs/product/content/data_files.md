# Data files

`labyrinthe::books::content::data_files`

| | |
| --- | --- |
| Status | Existing · changes planned in Suggestions |
| Parent | [`labyrinthe::books::content`](README.md) |

## Overview

Repeated entries (classes, races, powers, post-8th abilities, tables) as one YAML file per entry under `books/<book>/data/`, with prose fields in Markdown.

## User stories

- As a member of the rules committee, I want each entry in a file of its own, so that a change to one entry is a small, reviewable diff.

## Business rules

1. One entry per file; the first line names its schema.
2. Prose fields are Markdown; other values are structured fields.
3. `data/_files.yaml` is generated and never edited by hand.
4. *Planned in Suggestions:* A suggestion changes fields of existing files only; it never adds, removes or renames a file, nor touches `data/_files.yaml`.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::schemas`](schemas.md): Schemas. Each file declares and is validated against one.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::content::index`](index/README.md): Content index
