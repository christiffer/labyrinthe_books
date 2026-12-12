# Create a proposal

`labyrinthe::books::gateway::proposals::create`

| | |
| --- | --- |
| Status | Planned · Phase 3 · Contribute |
| Parent | [`labyrinthe::books::gateway::proposals`](README.md) |

## Overview

Takes edits (unit address, base hash, new text), a summary and a reason; validates; commits to a new branch; opens the pull request.

## User stories

- As a contributor, I want my edit to become a pull request in one step, so that I don't deal with branches.

## Business rules

1. Each edit names the unit's base hash; a stale edit refuses the whole proposal (see Staleness).
2. Errors block; warnings don't, but are listed in the PR body.
3. The written files are formatted by the repository's formatters (so pre-commit passes) and `data/_files.yaml` is never touched.
4. The proposal is stored before the PR is opened, and the call is idempotent (a client request ID), so a retry can't open two PRs.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::gateway::proposals::validate`](validate/README.md): Validation
- [`labyrinthe::books::gateway::proposals::staleness`](staleness.md): Staleness
- [`labyrinthe::books::gateway::proposals::pull_request`](pull_request.md): Pull request
- [`labyrinthe::books::gateway::proposals::attribution`](attribution.md): Attribution
- [`labyrinthe::books::identity::contribution_terms`](../../identity/contribution_terms.md): Contribution terms
- [`labyrinthe::books::gateway::audit_log`](../audit_log.md): Audit log

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::site::suggest_edit::submit`](../../site/suggest_edit/submit.md): Submit a suggestion
- [`labyrinthe::books::mcp::write::propose_change`](../../mcp/write/propose_change.md): propose_change
- [`labyrinthe::books::word::import::apply`](../../word/import/apply.md): Apply
