# propose_change

`labyrinthe::books::mcp::write::propose_change`

| | |
| --- | --- |
| Status | Planned · Suggestions |
| Parent | [`labyrinthe::books::mcp::write`](README.md) |

## Overview

Submits edits with a summary and reason; returns the PR link, its preview link and any warnings.

## User stories

- As a contributor, I want to say "submit it", so that my change becomes a suggestion for the committee.

## Business rules

1. Takes a `request_id` so a retried call can't create a second proposal.
2. Refused (with the reason) when the contributor hasn't accepted the current terms; the result links to accept them.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::gateway::proposals::create`](../../gateway/proposals/create.md): Create a proposal

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
