# Content validation

`labyrinthe::books::content::validation`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::content`](README.md) |

## Overview

Every structured entry is checked against what an entry of its kind must contain, so that a missing cost or misspelt field is caught when it is written.

## User stories

- As a member of the rules committee, I want an entry that doesn't fit its kind rejected, so that a typo can't break a book.

## Business rules

1. A change that breaks an entry's expected shape can't be accepted.
2. Entries of a kind not yet described aren't checked, and every kind should be described.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::content::entries`](entries.md): Structured entries
- [`labyrinthe::books::review::checks`](../review/checks.md): Automatic checks
