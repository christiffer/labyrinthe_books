# Tracked changes

`labyrinthe::books::word::import::tracked_changes`

| | |
| --- | --- |
| Status | Planned · Word round trip |
| Parent | [`labyrinthe::books::word::import`](README.md) |

## Overview

Reads the tracked insertions and deletions inside each unit's content control and computes the unit's new text.

## User stories

- As a contributor, I want exactly the changes I tracked applied, so that nothing else in the document leaks into the books.

## Business rules

1. Only changes inside unlocked unit controls count.
2. Untouched units are never re-converted from Word, so Word's formatting can't change them.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::word::export::anchors`](../export/anchors.md): Anchors

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::word::import::apply`](apply.md): Apply
