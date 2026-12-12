# Data files

`labyrinthe::books::content::data_files`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::content`](README.md) |

## Overview

Repeated entries (classes, races, powers, post-8th abilities, tables) as one YAML file per entry under `books/<book>/data/`, with prose fields in Markdown. `data/_files.yaml` lists every folder's files so a chapter can include a whole folder (`each-file`).

## User stories

- As a member of the rules committee, I want each entry in a file of its own, so that a change to one entry is a small, reviewable diff.
- As a maintainer, I want a new file in a data folder picked up by the chapter that renders the folder, so that adding an entry needs no chapter edit.

## Business rules

1. One entry per file; the first line names its schema.
2. Prose fields are Markdown; other values are structured fields.
3. `data/_files.yaml` is generated (`devbox run generate`) and never edited by hand; a stale one fails pre-commit and CI.
4. Files are listed in natural-sort order, or in the order of the folder's `_order.yaml`, which must name every file in it.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::schemas`](schemas.md): Schemas

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::layout::components`](../layout/components.md): Components
- [`labyrinthe::books::ci::pre_commit`](../ci/pre_commit.md): Pre-commit hooks
