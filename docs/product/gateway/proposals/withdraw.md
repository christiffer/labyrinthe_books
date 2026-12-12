# Withdraw a proposal

`labyrinthe::books::gateway::proposals::withdraw`

| | |
| --- | --- |
| Status | Planned · Phase 3 · Contribute |
| Parent | [`labyrinthe::books::gateway::proposals`](README.md) |

## Overview

The contributor closes their own proposal; the PR is closed with a comment and the branch deleted.

## User stories

- As a contributor who changed my mind, I want to withdraw my suggestion, so that the committee doesn't spend time on it.

## Business rules

1. Only while the PR is open.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::gateway::github_app`](../github_app.md): GitHub App

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::site::suggest_edit::my_suggestions`](../../site/suggest_edit/my_suggestions.md): My suggestions
- [`labyrinthe::books::mcp::write::withdraw_proposal`](../../mcp/write/withdraw_proposal.md): withdraw_proposal
