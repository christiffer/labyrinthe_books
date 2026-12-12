# Anchors

`labyrinthe::books::word::export::anchors`

| | |
| --- | --- |
| Status | Planned · Phase 5 · Word |
| Parent | [`labyrinthe::books::word::export`](README.md) |

## Overview

Each editable unit is wrapped in a Word content control tagged with its address and base hash; text that isn't a unit is in locked content controls, so Word stops edits there.

## User stories

- As the import, I want to know which source unit each changed paragraph belongs to, so that I change the right file and field.

## Business rules

1. Built from the site's unit markers.
2. Track Changes is switched on in the document's settings.
3. A short note at the top explains: use Track Changes, edit only unlocked text, comments are welcome.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::site::unit_markers`](../../site/unit_markers.md): Unit markers
- [`labyrinthe::books::content::index::units`](../../content/index/units/README.md): Units

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::word::export::download`](download.md): Download
- [`labyrinthe::books::word::import::tracked_changes`](../import/tracked_changes.md): Tracked changes
