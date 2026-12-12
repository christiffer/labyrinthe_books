# MCP server

`labyrinthe::books::mcp`

| | |
| --- | --- |
| Status | Planned · Phase 2 · Read |
| Parent | [`labyrinthe::books`](../README.md) |
| Sub-features | [`labyrinthe::books::mcp::server`](server.md)<br>[`labyrinthe::books::mcp::auth`](auth.md)<br>[`labyrinthe::books::mcp::instructions`](instructions.md)<br>[`labyrinthe::books::mcp::read`](read/README.md)<br>[`labyrinthe::books::mcp::write`](write/README.md) |

## Overview

A remote Model Context Protocol server, so that people can read, ask about and change the rules from a chat assistant (claude.ai as a custom connector, or any MCP client).

## User stories

- As a player, I want to ask Claude about the rules and get answers from the actual books, so that I don't have to search PDFs.
- As a contributor, I want to say "fix the cost of Fireball to 40" in chat, so that a suggestion is made without my leaving the conversation.

## Business rules

1. The tools are thin wrappers around the gateway API: no business logic in the MCP layer.
2. Tool results carry edition, commit and site links, so the assistant can cite its source.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::gateway::api`](../gateway/api.md): Gateway API

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
