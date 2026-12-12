# MCP endpoint

`labyrinthe::books::mcp::server`

| | |
| --- | --- |
| Status | Planned · Read MCP · changes planned in Suggestions |
| Parent | [`labyrinthe::books::mcp`](README.md) |

## Overview

A public Streamable HTTP endpoint, `/mcp`, on the gateway's host, with the read tools and no sign-in.

## User stories

- As a reader, I want to add the connector without signing in, so that reading the rules has no barrier.

## Business rules

1. Anyone can connect; it offers only read tools.
2. Works with any MCP client that supports remote servers, claude.ai custom connectors included.
3. *Planned in Suggestions:* Readers keep this endpoint; contributors connect to `/mcp/contribute` instead, which has the same read tools.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::platform::hosting`](../platform/hosting.md): Hosting
- [`labyrinthe::books::mcp::instructions`](instructions.md): Server instructions

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::mcp::auth`](auth.md): MCP authorization
