# Reference check

`labyrinthe::books::gateway::proposals::validate::references`

| | |
| --- | --- |
| Status | Planned · Phase 3 · Contribute |
| Parent | [`labyrinthe::books::gateway::proposals::validate`](README.md) |

## Overview

Every link `#slug` or `#book:slug` in the new text points at a target, and a renamed title doesn't leave references dangling.

## User stories

- As a contributor, I want to hear that a link I wrote points nowhere, so that the build doesn't fail on my PR.

## Business rules

1. Error: a link to a missing target in a book that is in the repository (the build would fail).
2. Warning: a link to a book not in the repository yet (it prints as text until the book arrives).
3. Error: renaming a target that other entries reference, unless the proposal also updates them, or the entry gets an `id` (the committee's choice; the message says so).

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::references`](../../../content/references.md): References
- [`labyrinthe::books::content::index::entries`](../../../content/index/entries.md): Entries

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
