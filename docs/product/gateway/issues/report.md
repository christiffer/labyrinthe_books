# Report an issue

`labyrinthe::books::gateway::issues::report`

| | |
| --- | --- |
| Status | Planned · Suggestions |
| Parent | [`labyrinthe::books::gateway::issues`](README.md) |

## Overview

Creates an issue: title, description, the entries concerned (linked), the reporter's display name and channel.

## User stories

- As a player, I want to raise a contradiction between two rules, so that the committee settles it.

## Business rules

1. Labelled `reported` and `via: …`, and `book: <book>` for each entry's book.
2. At least one entry or a book must be named.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::gateway::github_app`](../github_app.md): GitHub App
- [`labyrinthe::books::gateway::abuse_controls::contribution_limits`](../abuse_controls/contribution_limits.md): Contribution limits

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::site::suggest_edit::report_issue`](../../site/suggest_edit/report_issue.md): Report a problem
- [`labyrinthe::books::mcp::write::report_rules_issue`](../../mcp/write/report_rules_issue.md): report_rules_issue
- [`labyrinthe::books::word::import::comments`](../../word/import/comments.md): Comments
