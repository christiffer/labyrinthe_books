# Export metadata

`labyrinthe::books::word::export::metadata`

| | |
| --- | --- |
| Status | Planned · Word round trip |
| Parent | [`labyrinthe::books::word::export`](README.md) |

## Overview

Document properties naming the export ID, book, chapter and base commit; the export is recorded by the gateway, and documents are cached in a private `exports` bucket.

## User stories

- As the import, I want to know what a document was exported from, so that I can check it and branch from the same commit.

## Business rules

None beyond its parent's.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::platform::storage`](../../platform/storage.md): Storage

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::word::export::download`](download.md): Download
- [`labyrinthe::books::word::import::verify`](../import/verify.md): Verify
