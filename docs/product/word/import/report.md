# Import report

`labyrinthe::books::word::import::report`

| | |
| --- | --- |
| Status | Planned · Phase 5 · Word |
| Parent | [`labyrinthe::books::word::import`](README.md) |

## Overview

The result of an import: each unit applied, stale, refused or unsupported, with the PR link.

## User stories

- As a contributor, I want a clear account of what happened to every change, so that I trust the round trip.

## Business rules

1. Shown after upload and kept with the proposal on "My suggestions".

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::word::import::apply`](apply.md): Apply
- [`labyrinthe::books::word::import::unsupported`](unsupported.md): Unsupported edits
- [`labyrinthe::books::word::import::untracked_changes`](untracked_changes.md): Untracked changes
- [`labyrinthe::books::site::suggest_edit::my_suggestions`](../../site/suggest_edit/my_suggestions.md): My suggestions

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
