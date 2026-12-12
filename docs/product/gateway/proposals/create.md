# Create a proposal

`labyrinthe::books::gateway::proposals::create`

| | |
| --- | --- |
| Status | Planned · Suggestions |
| Parent | [`labyrinthe::books::gateway::proposals`](README.md) |

## Overview

Takes edits (unit address, new text), the `main` commit they were read at, a summary and a reason; validates; commits to a new branch; opens the pull request.

## User stories

- As a contributor, I want my edit to become a pull request in one step, so that I don't deal with branches.

## Business rules

1. Edits apply to the files as they were at the commit they were read at, and the branch starts from it. An edit never silently overwrites a later change: if `main` has moved, the PR shows it and the committee resolves any conflict.
2. Errors block; warnings don't, but are listed in the PR body.
3. The written files are formatted by the repository's formatters (so pre-commit passes) and `data/_files.yaml` is never touched.
4. The call is idempotent (a client request ID), so a retry can't open two PRs.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::gateway::proposals::validate`](validate/README.md): Validation
- [`labyrinthe::books::gateway::proposals::pull_request`](pull_request.md): Pull request
- [`labyrinthe::books::gateway::proposals::attribution`](attribution.md): Attribution
- [`labyrinthe::books::identity::contribution_terms`](../../identity/contribution_terms.md): Contribution terms

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::site::suggest_edit::submit`](../../site/suggest_edit/submit.md): Submit a suggestion
- [`labyrinthe::books::mcp::write::propose_change`](../../mcp/write/propose_change.md): propose_change
- [`labyrinthe::books::word::import::apply`](../../word/import/apply.md): Apply
