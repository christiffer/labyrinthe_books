# Schema check

`labyrinthe::books::gateway::proposals::validate::schema`

| | |
| --- | --- |
| Status | Planned · Phase 3 · Contribute |
| Parent | [`labyrinthe::books::gateway::proposals::validate`](README.md) |

## Overview

After applying the edits, each changed data file still matches its schema.

## User stories

- As a contributor, I want to hear immediately that a cost must be a number, so that I fix it before submitting.

## Business rules

1. Uses the repository's `check-schemas.sh` with the pinned check-jsonschema.
2. Error on any schema violation, mapped back to the unit when possible.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::schemas`](../../../content/schemas.md): Schemas
- [`labyrinthe::books::platform::toolchain_image`](../../../platform/toolchain_image.md): Toolchain image

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
