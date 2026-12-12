# Report a problem

`labyrinthe::books::site::suggest_edit::report_issue`

| | |
| --- | --- |
| Status | Planned · Phase 4 · Suggest an edit |
| Parent | [`labyrinthe::books::site::suggest_edit`](README.md) |

## Overview

For a question or a problem the reader can't fix themselves (a rule that contradicts another, a missing table): describe it, and it becomes a GitHub issue that points at the entry.

## User stories

- As a player, I want to flag a rules problem without proposing the wording, so that the maintainers can decide.

## Business rules

1. Requires sign-in.
2. Possible duplicates (open issues about the same entry) are shown before submitting.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::gateway::issues::report`](../../gateway/issues/report.md): Report an issue
- [`labyrinthe::books::gateway::issues::duplicates`](../../gateway/issues/duplicates.md): Duplicate detection
- [`labyrinthe::books::identity::login`](../../identity/login/README.md): Sign-in

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::site::suggest_edit::entry_points`](entry_points.md): Entry points
