# Gateway API

`labyrinthe::books::gateway::api`

| | |
| --- | --- |
| Status | Planned · Read MCP |
| Parent | [`labyrinthe::books::gateway`](README.md) |

## Overview

The gateway's HTTP/JSON API that the MCP server (and later channels) call.

## User stories

- As a channel, I want one documented API, so that adding a channel adds no business logic.

## Business rules

1. Versioned (`/api/v1`), described with OpenAPI.
2. Read endpoints are anonymous.
3. Errors are structured (code, message, details per unit) so channels can explain them.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::gateway::abuse_controls`](abuse_controls/README.md): Abuse controls

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::mcp`](../mcp/README.md): MCP server
- [`labyrinthe::books::mcp::read`](../mcp/read/README.md): Read tools
- [`labyrinthe::books::mcp::write`](../mcp/write/README.md): Write tools
