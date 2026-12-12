# Untracked changes

`labyrinthe::books::word::import::untracked_changes`

| | |
| --- | --- |
| Status | Planned · Word round trip |
| Parent | [`labyrinthe::books::word::import`](README.md) |

## Overview

Detects text in a unit that differs from its base without being tracked (edits made with Track Changes off).

## User stories

- As a contributor who forgot Track Changes, I want to be told which paragraphs, so that I can redo them tracked.

## Business rules

1. Such a unit is refused and listed in the report; other units still go ahead.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::word::import::report`](report.md): Import report
