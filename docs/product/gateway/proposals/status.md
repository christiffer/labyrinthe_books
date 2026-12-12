# Proposal status

`labyrinthe::books::gateway::proposals::status`

| | |
| --- | --- |
| Status | Planned · Phase 3 · Contribute |
| Parent | [`labyrinthe::books::gateway::proposals`](README.md) |

## Overview

A proposal's state, from the PR's state and CI: `open`, `checks_failed`, `in_review`, `changes_requested`, `merged`, `released` (in a release `vYY.MM.N`), `closed` or `withdrawn`, with preview links.

## User stories

- As a contributor, I want to know where my change is without opening GitHub, so that I know whether anything is needed from me.

## Business rules

1. Updated from webhooks; `released` when a release tag contains the merge commit.
2. Status includes the public preview links once CI has uploaded them.
3. Visible to its contributor and to the committee; the PR itself is public on GitHub anyway.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::gateway::github_app`](../github_app.md): GitHub App
- [`labyrinthe::books::ci::previews::links`](../../ci/previews/links.md): Preview links
- [`labyrinthe::books::ci::release`](../../ci/release.md): Release

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::site::suggest_edit::my_suggestions`](../../site/suggest_edit/my_suggestions.md): My suggestions
- [`labyrinthe::books::gateway::proposals::feedback`](feedback.md): Review feedback
- [`labyrinthe::books::gateway::notifications`](../notifications.md): Notifications
- [`labyrinthe::books::mcp::write::proposal_status`](../../mcp/write/proposal_status.md): proposal_status
- [`labyrinthe::books::mcp::write::list_my_proposals`](../../mcp/write/list_my_proposals.md): list_my_proposals
