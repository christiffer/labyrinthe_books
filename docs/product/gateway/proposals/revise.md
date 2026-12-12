# Revise a proposal

`labyrinthe::books::gateway::proposals::revise`

| | |
| --- | --- |
| Status | Planned · Phase 3 · Contribute |
| Parent | [`labyrinthe::books::gateway::proposals`](README.md) |

## Overview

While the PR is open, the contributor changes their edits; the gateway pushes a new commit to the same branch.

## User stories

- As a contributor asked to change a word, I want to update my suggestion, so that the conversation stays on one PR.

## Business rules

1. Same validation as create; base hashes are the PR branch's current text.
2. Only the proposal's contributor revises; the committee edits the branch on GitHub directly.
3. Not allowed once merged, closed or withdrawn.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::gateway::proposals::validate`](validate/README.md): Validation
- [`labyrinthe::books::gateway::proposals::pull_request`](pull_request.md): Pull request

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::site::suggest_edit::my_suggestions`](../../site/suggest_edit/my_suggestions.md): My suggestions
- [`labyrinthe::books::mcp::write::revise_proposal`](../../mcp/write/revise_proposal.md): revise_proposal
