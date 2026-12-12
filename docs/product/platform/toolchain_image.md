# Toolchain image

`labyrinthe::books::platform::toolchain_image`

| | |
| --- | --- |
| Status | Planned · Phase 1 · Foundations |
| Parent | [`labyrinthe::books::platform`](README.md) |

## Overview

A container image with the repository's Devbox toolchain (plus pandoc for Word), built by CI from `devbox.json`, so the gateway formats, validates and renders with exactly the versions CI uses.

## User stories

- As the gateway, I want the same yamlfmt and schema checker as pre-commit, so that a proposal I accept never fails CI on formatting.

## Business rules

1. Rebuilt and tagged whenever `devbox.json` or `devbox.lock` changes on `main`, and published to GHCR.
2. The gateway image builds on it; the gateway refuses to start if the toolchain version doesn't match the content it serves (warns and reloads after an upgrade).

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::build::toolchain`](../build/toolchain.md): Toolchain

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::platform::hosting`](hosting.md): Hosting
- [`labyrinthe::books::gateway::content_sync`](../gateway/content_sync.md): Content sync
- [`labyrinthe::books::gateway::proposals::validate::schema`](../gateway/proposals/validate/schema.md): Schema check
- [`labyrinthe::books::gateway::proposals::quick_preview`](../gateway/proposals/quick_preview.md): Quick preview
- [`labyrinthe::books::word::export::render`](../word/export/render.md): Render
