# Editor

`labyrinthe::books::site::suggest_edit::editor`

| | |
| --- | --- |
| Status | Planned · Suggestions |
| Parent | [`labyrinthe::books::site::suggest_edit`](README.md) |

## Overview

The gateway page where a contributor edits: the entry's units, current text on the left, an editable copy on the right, a live preview rendered as on the site, and the differences highlighted.

## User stories

- As a contributor, I want to see my change as it will read, so that I don't break the formatting.

## Business rules

1. Requires sign-in; a reader who isn't signed in is sent to sign in and back to the same unit.
2. Edits are made against `main`; if `main` differs from the released page the reader came from, the editor says so and shows the current text.
3. Bold, italic and line breaks have buttons; Markdown is shown but not required.
4. Validation warnings (from the proposal preview) appear before submitting.
5. The editor records the commit the text was read at, which the proposal branches from.
6. Several units of one entry can be changed in one suggestion.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::identity::login`](../../identity/login/README.md): Sign-in
- [`labyrinthe::books::gateway::proposals::preview`](../../gateway/proposals/preview.md): Proposal preview
- [`labyrinthe::books::content::index::editions`](../../content/index/editions.md): Editions

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::site::suggest_edit::entry_points`](entry_points.md): Entry points
