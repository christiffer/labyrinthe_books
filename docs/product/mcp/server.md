# MCP endpoints

`labyrinthe::books::mcp::server`

| | |
| --- | --- |
| Status | Planned · Phase 2 · Read |
| Parent | [`labyrinthe::books::mcp`](README.md) |

## Overview

Two Streamable HTTP endpoints on the gateway's host: `/mcp` (public, read tools only, no sign-in) and `/mcp/contribute` (OAuth, read and write tools).

## User stories

- As a reader, I want to add the connector without signing in, so that reading the rules has no barrier.

## Business rules

1. Two endpoints because an MCP connection is either authenticated or not; a reader shouldn't face a sign-in, a contributor needs one.
2. Both list the same read tools with the same results.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::platform::hosting`](../platform/hosting.md): Hosting
- [`labyrinthe::books::mcp::instructions`](instructions.md): Server instructions

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
