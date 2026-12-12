# Comments

`labyrinthe::books::word::import::comments`

| | |
| --- | --- |
| Status | Planned · Phase 5 · Word |
| Parent | [`labyrinthe::books::word::import`](README.md) |

## Overview

Word comments carried into the pull request: those in a unit listed under that unit in the PR body, the rest in a general section.

## User stories

- As a reviewer in Word, I want my margin notes to reach the maintainers, so that I can explain or ask without changing text.

## Business rules

1. Credited to the contributor's display name, not the name in Word.
2. A document with comments but no changes can be submitted as an issue instead.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::gateway::issues::report`](../../gateway/issues/report.md): Report an issue

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::word::import::apply`](apply.md): Apply
