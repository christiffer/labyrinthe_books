# Suggest an edit

`labyrinthe::books::site::suggest_edit`

| | |
| --- | --- |
| Status | Planned · Phase 4 · Suggest an edit |
| Parent | [`labyrinthe::books::site`](../README.md) |
| Sub-features | [`labyrinthe::books::site::suggest_edit::entry_points`](entry_points.md)<br>[`labyrinthe::books::site::suggest_edit::editor`](editor.md)<br>[`labyrinthe::books::site::suggest_edit::submit`](submit.md)<br>[`labyrinthe::books::site::suggest_edit::report_issue`](report_issue.md)<br>[`labyrinthe::books::site::suggest_edit::my_suggestions`](my_suggestions.md) |

## Overview

A "Suggest an edit" action on the site: pick the text, change it in a simple editor, say why, and it becomes a pull request. No GitHub account, no Markdown knowledge needed beyond bold and italics.

## User stories

- As a player reading the site, I want to fix a mistake where I see it, so that I don't have to find out how to report it.

## Business rules

1. The site stays static on GitHub Pages; the action links to the gateway, which serves the editor.
2. Every suggestion goes through the same proposal pipeline as the other channels.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::gateway::proposals`](../../gateway/proposals/README.md): Proposals
- [`labyrinthe::books::identity::login`](../../identity/login/README.md): Sign-in

## Depends on

Features that must be delivered before it can be.

- [`labyrinthe::books::gateway::proposals`](../../gateway/proposals/README.md): Proposals
- [`labyrinthe::books::site::unit_markers`](../unit_markers.md): Unit markers

## Used by

Features that use or depend on this one.

None.
