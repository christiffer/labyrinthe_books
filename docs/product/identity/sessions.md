# Sessions

`labyrinthe::books::identity::sessions`

| | |
| --- | --- |
| Status | Planned · Phase 3 · Contribute |
| Parent | [`labyrinthe::books::identity`](README.md) |

## Overview

How a signed-in person stays signed in: a cookie session on the gateway's web pages, and OAuth access tokens for MCP clients.

## User stories

- As a contributor using Claude, I want to connect once, so that I don't sign in again every conversation.

## Business rules

1. Web: secure, HTTP-only, SameSite=Lax cookie; 30-day sliding expiry.
2. MCP: access tokens valid 1 hour, refresh tokens 30 days, revocable from the contributor's page.
3. Suspending a contributor revokes every session and token at once.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::identity::login`](login/README.md): Sign-in
- [`labyrinthe::books::gateway::api`](../gateway/api.md): Gateway API
- [`labyrinthe::books::mcp::auth`](../mcp/auth.md): MCP authorization
