# Write tools

`labyrinthe::books::mcp::write`

| | |
| --- | --- |
| Status | Planned · Phase 3 · Contribute |
| Parent | [`labyrinthe::books::mcp`](../README.md) |
| Sub-features | [`labyrinthe::books::mcp::write::preview_change`](preview_change.md)<br>[`labyrinthe::books::mcp::write::propose_change`](propose_change.md)<br>[`labyrinthe::books::mcp::write::proposal_status`](proposal_status.md)<br>[`labyrinthe::books::mcp::write::list_my_proposals`](list_my_proposals.md)<br>[`labyrinthe::books::mcp::write::reply_to_feedback`](reply_to_feedback.md)<br>[`labyrinthe::books::mcp::write::revise_proposal`](revise_proposal.md)<br>[`labyrinthe::books::mcp::write::withdraw_proposal`](withdraw_proposal.md)<br>[`labyrinthe::books::mcp::write::report_rules_issue`](report_rules_issue.md) |

## Overview

Tools for proposing changes and reporting problems, on the `/mcp/contribute` endpoint only.

## User stories

- As a contributor, I want to make and follow suggestions without leaving chat, so that contributing fits how I already work.

## Business rules

1. Each write tool's description tells the assistant to show the person the change and get their agreement first; clients also confirm tool calls.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::mcp::auth`](../auth.md): MCP authorization
- [`labyrinthe::books::gateway::api`](../../gateway/api.md): Gateway API

## Depends on

Features that must be delivered before it can be.

- [`labyrinthe::books::gateway::proposals`](../../gateway/proposals/README.md): Proposals

## Used by

Features that use or depend on this one.

None.
