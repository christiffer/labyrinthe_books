# Apply

`labyrinthe::books::word::import::apply`

| | |
| --- | --- |
| Status | Planned · Word round trip |
| Parent | [`labyrinthe::books::word::import`](README.md) |

## Overview

Turns the units' new texts into one proposal and submits it.

## User stories

- As a contributor, I want one suggestion for my whole document, so that the committee reviews it together.

## Business rules

1. One upload = one proposal = one PR, split into several proposals if it exceeds the unit limit (one per chapter).
2. The branch starts from the export's base commit, so the edits apply to the text as exported; if `main` has moved, the committee resolves it on the PR.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::gateway::proposals::create`](../../gateway/proposals/create.md): Create a proposal
- [`labyrinthe::books::word::import::tracked_changes`](tracked_changes.md): Tracked changes
- [`labyrinthe::books::word::import::formatting`](formatting.md): Formatting changes
- [`labyrinthe::books::word::import::comments`](comments.md): Comments

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::word::import::report`](report.md): Import report
