# Chapter prose units

`labyrinthe::books::content::index::units::chapter_prose`

| | |
| --- | --- |
| Status | Planned · Later |
| Parent | [`labyrinthe::books::content::index::units`](README.md) |

## Overview

Prose written directly in `chapters/*.typ` (not via `text/` or `data/`), as units of consecutive prose lines, using the same prose-line detection as `scripts/changes.py`.

## User stories

- As a contributor, I want to correct text that lives in a Typst chapter, so that every part of a book can be edited.

## Business rules

1. Until this ships, chapter prose is searchable and readable (entries carry rendered text) but not editable; tools say so instead of failing.
2. Only lines `changes.py` treats as prose are units; Typst code never is.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
