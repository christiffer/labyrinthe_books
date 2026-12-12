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
2. A schema line naming a schema that doesn't exist fails the check.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::content::books`](books.md): Book definition
- [`labyrinthe::books::content::data_files`](data_files.md): Data files
- [`labyrinthe::books::ci::pre_commit`](../ci/pre_commit.md): Pre-commit hooks
