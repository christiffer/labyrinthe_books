# Proposal preview

`labyrinthe::books::gateway::proposals::preview`

| | |
| --- | --- |
| Status | Planned · Phase 3 · Contribute |
| Parent | [`labyrinthe::books::gateway::proposals`](README.md) |

## Overview

A dry run: apply the edits to a scratch copy, validate, and return the source diff and every warning, without creating anything.

## User stories

- As a contributor (or Claude on my behalf), I want to see exactly what would change and any problems before submitting, so that I submit once, correctly.

## Business rules

1. Uses exactly the steps `create` uses, so a clean preview means a clean submit (unless `main` moves).
2. Available to anyone signed in, before accepting the terms or (in approval mode) being approved.
3. Creates no branch, PR or stored proposal.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::gateway::proposals::validate`](validate/README.md): Validation
- [`labyrinthe::books::gateway::proposals::staleness`](staleness.md): Staleness

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::site::suggest_edit::editor`](../../site/suggest_edit/editor.md): Editor
- [`labyrinthe::books::mcp::write::preview_change`](../../mcp/write/preview_change.md): preview_change
