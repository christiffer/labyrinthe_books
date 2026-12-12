# Write tools

`labyrinthe::books::mcp::write`

| | |
| --- | --- |
| Status | Planned · Suggestions |
| Parent | [`labyrinthe::books::mcp`](../README.md) |
| Sub-features | [`labyrinthe::books::mcp::write::preview_change`](preview_change.md)<br>[`labyrinthe::books::mcp::write::propose_change`](propose_change.md)<br>[`labyrinthe::books::mcp::write::report_rules_issue`](report_rules_issue.md)<br>[`labyrinthe::books::mcp::write::get_editable_units`](get_editable_units.md) |

## Overview

Tools for proposing changes and reporting problems, on the `/mcp/contribute` endpoint only.

## User stories

- As a contributor, I want to make and follow suggestions without leaving chat, so that contributing fits how I already work.

## Business rules

1. Each write tool's description tells the assistant to show the person the change and get their agreement first; clients also confirm tool calls.
2. On `/mcp/contribute` the server instructions add the editing conventions: references, Markdown escapes, the glossary, preview before proposing, and rules problems go to issues.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::mcp::auth`](../auth.md): MCP authorization
- [`labyrinthe::books::mcp::instructions`](../instructions.md): Server instructions
- [`labyrinthe::books::gateway::api`](../../gateway/api.md): Gateway API

## Depends on

Features that must be delivered before it can be.

- [`labyrinthe::books::gateway::proposals`](../../gateway/proposals/README.md): Proposals

## Used by

Features that use or depend on this one.

None.
