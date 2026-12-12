# Schemas

`labyrinthe::books::content::schemas`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::content`](README.md) |

## Overview

JSON Schemas (`books/lib/schemas/`) for every data type and for `book.yaml`, checked by `scripts/check-schemas.sh` in pre-commit and CI.

## User stories

- As a member of the rules committee, I want a data file that doesn't fit its type rejected, so that a typo can't break a book.

## Business rules

1. A data file without a schema line isn't validated; every file should have one.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::content::data_files`](data_files.md): Data files
- [`labyrinthe::books::content::index::units::data_fields`](index/units/data_fields.md): Data field units
- [`labyrinthe::books::ci::check`](../ci/check.md): Check
- [`labyrinthe::books::gateway::proposals::validate::schema`](../gateway/proposals/validate/schema.md): Schema check
- [`labyrinthe::books::gateway::proposals::new_entry`](../gateway/proposals/new_entry.md): New entries
