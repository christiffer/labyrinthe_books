# Unsupported edits

`labyrinthe::books::word::import::unsupported`

| | |
| --- | --- |
| Status | Planned · Word round trip |
| Parent | [`labyrinthe::books::word::import`](README.md) |

## Overview

Detects and reports what the import can't apply: edits in locked or unanchored text, added or removed table rows and columns, moved sections, images.

## User stories

- As a contributor, I want to know which of my edits weren't applied and why, so that I can raise them another way.

## Business rules

1. Never guessed, never silently dropped: every unapplied change is in the report.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::word::import::report`](report.md): Import report
