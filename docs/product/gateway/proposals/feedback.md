# Review feedback

`labyrinthe::books::gateway::proposals::feedback`

| | |
| --- | --- |
| Status | Planned · Phase 3 · Contribute |
| Parent | [`labyrinthe::books::gateway::proposals`](README.md) |

## Overview

The committee's review comments and PR comments, shown to the contributor with their proposal.

## User stories

- As a contributor, I want to read the committee's questions where I submitted, so that I can answer them without a GitHub account.

## Business rules

1. Comments by people (not bots) on the PR are relayed, with the commenter's GitHub name.
2. A contributor's reply (from the proposal page or MCP) is posted to the PR by the App, prefixed with the contributor's display name.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::gateway::github_app`](../github_app.md): GitHub App
- [`labyrinthe::books::gateway::proposals::status`](status.md): Proposal status

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::site::suggest_edit::my_suggestions`](../../site/suggest_edit/my_suggestions.md): My suggestions
- [`labyrinthe::books::gateway::notifications`](../notifications.md): Notifications
- [`labyrinthe::books::mcp::write::proposal_status`](../../mcp/write/proposal_status.md): proposal_status
- [`labyrinthe::books::mcp::write::reply_to_feedback`](../../mcp/write/reply_to_feedback.md): reply_to_feedback
