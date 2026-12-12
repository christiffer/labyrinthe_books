# Scope check

`labyrinthe::books::gateway::proposals::validate::scope`

| | |
| --- | --- |
| Status | Planned · Phase 3 · Contribute |
| Parent | [`labyrinthe::books::gateway::proposals::validate`](README.md) |

## Overview

The edit targets a unit that exists on `main` and is editable.

## User stories

- As a member of the rules committee, I want services kept away from code and generated files, so that a suggestion can only change rules text.

## Business rules

1. Error: unknown unit, non-editable unit (chapter prose until it ships), or anything that isn't a unit (Typst code, `book.yaml`, `_files.yaml`, schemas, scripts).
2. Warning: a `renames_target` unit (the title changes and so does its slug).
3. Warning: a unit in a shared file, naming every book it changes.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::index::units`](../../../content/index/units/README.md): Units
- [`labyrinthe::books::content::shared_content`](../../../content/shared_content.md): Shared content

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
