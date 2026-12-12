# Duplicate detection

`labyrinthe::books::gateway::issues::duplicates`

| | |
| --- | --- |
| Status | Planned · Phase 3 · Contribute |
| Parent | [`labyrinthe::books::gateway::issues`](README.md) |

## Overview

Before reporting, lists open issues that mention the same entries or similar words.

## User stories

- As a player, I want to see whether my problem is already known, so that I can add to it instead.

## Business rules

1. Shown, never enforced; the reporter can still create a new issue or add a comment to an existing one (posted by the App with their display name).

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::gateway::github_app`](../github_app.md): GitHub App

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::site::suggest_edit::report_issue`](../../site/suggest_edit/report_issue.md): Report a problem
- [`labyrinthe::books::mcp::write::report_rules_issue`](../../mcp/write/report_rules_issue.md): report_rules_issue
