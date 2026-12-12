# Entry points

`labyrinthe::books::site::suggest_edit::entry_points`

| | |
| --- | --- |
| Status | Planned · Phase 4 · Suggest an edit |
| Parent | [`labyrinthe::books::site::suggest_edit`](README.md) |

## Overview

A small "Suggest an edit" link beside each entry heading and an edit icon on each marked block, opening the gateway's editor on that entry or unit.

## User stories

- As a reader, I want the edit link right where the text is, so that I don't have to describe where the mistake is.

## Business rules

1. Links go to `<gateway>/suggest?unit=<address>` or `?entry=<book>:<slug>`; with no JavaScript they still work.
2. Shown only on editable units; text that isn't editable yet offers "Report a problem" instead.
3. Hidden when printing and ignored by Pagefind.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::site::unit_markers`](../unit_markers.md): Unit markers
- [`labyrinthe::books::site::suggest_edit::editor`](editor.md): Editor
- [`labyrinthe::books::site::suggest_edit::report_issue`](report_issue.md): Report a problem

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
