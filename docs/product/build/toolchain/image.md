# Toolchain image

`labyrinthe::books::build::toolchain::image`

| | |
| --- | --- |
| Status | Planned · Read MCP · changes planned in Word round trip |
| Parent | [`labyrinthe::books::build::toolchain`](README.md) |

## Overview

A container image with the repository's Devbox toolchain, built by CI from `devbox.json`, so the gateway builds and checks with exactly the versions CI uses.

## User stories

- As the gateway, I want the same Typst as CI, so that the index I build matches the books exactly.

## Business rules

1. Rebuilt and tagged whenever `devbox.json` or `devbox.lock` changes on `main`, and published to GHCR.
2. The gateway image builds on it; the gateway refuses to start if the toolchain version doesn't match the content it serves (warns and reloads after an upgrade).
3. *Planned in Word round trip:* Also includes pandoc, for the Word export.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::build::toolchain`](README.md): Toolchain

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::platform::hosting`](../../platform/hosting.md): Hosting
- [`labyrinthe::books::gateway::content_sync`](../../gateway/content_sync.md): Content sync
- [`labyrinthe::books::gateway::proposals::validate::schema`](../../gateway/proposals/validate/schema.md): Schema check
- [`labyrinthe::books::word::export::render`](../../word/export/render.md): Render
