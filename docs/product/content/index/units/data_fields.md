# Data field units

`labyrinthe::books::content::index::units::data_fields`

| | |
| --- | --- |
| Status | Planned · Phase 1 · Foundations |
| Parent | [`labyrinthe::books::content::index::units`](README.md) |

## Overview

Each string or integer leaf of a data file is a unit, addressed by the file's path and a JSON Pointer: `books/wizards-grimoire/data/spells/fireball.yaml#/levels/1/description`.

## User stories

- As a contributor, I want to correct one level's description of a class, so that I don't have to touch the rest of the file.

## Business rules

1. Address = root-relative path + `#` + RFC 6901 JSON Pointer.
2. A unit's `kind` comes from its schema: `markdown` for prose fields, `scalar` for others (`cost`, `max`, table cells).
3. A `title` unit is marked `renames_target`, since changing it changes the entry's slug.
4. `id`, `index` and the schema line are not units.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::schemas`](../../schemas.md): Schemas. To tell prose fields from scalars.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
