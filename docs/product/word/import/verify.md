# Verify

`labyrinthe::books::word::import::verify`

| | |
| --- | --- |
| Status | Planned · Word round trip |
| Parent | [`labyrinthe::books::word::import`](README.md) |

## Overview

Checks the document is one of our exports (known export ID, matching book and commit) and that its anchors are intact.

## User stories

- As a member of the rules committee, I want an import accepted only from a real export, so that someone can't fabricate unit addresses.

## Business rules

1. Unknown export IDs are refused.
2. A unit whose content control was deleted or altered is reported, not applied.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::word::export::metadata`](../export/metadata.md): Export metadata

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
