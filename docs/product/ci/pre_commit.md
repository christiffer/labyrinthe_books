# Pre-commit hooks

`labyrinthe::books::ci::pre_commit`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::ci`](README.md) |

## Overview

`.pre-commit-config.yaml`: on every commit, YAML and JSON validation and formatting (yamlfmt, typstyle), whitespace fixes, schema validation and the regeneration of `data/_files.yaml`, with the tools pinned in Devbox (`scripts/tool.sh`).

## User stories

- As a contributor, I want formatting and validation done when I commit, so that review is about content.

## Business rules

1. The hooks run the Devbox-pinned tools, so they format as CI checks.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::build::toolchain`](../build/toolchain.md): Toolchain
- [`labyrinthe::books::content::schemas`](../content/schemas.md): Schemas
- [`labyrinthe::books::content::data_files`](../content/data_files.md): Data files

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::ci::check`](check.md): Check
