# Monitoring

`labyrinthe::books::platform::monitoring`

| | |
| --- | --- |
| Status | Planned · Phase 2 · Read |
| Parent | [`labyrinthe::books::platform`](README.md) |

## Overview

Uptime checks, error alerts and basic usage counts for the gateway and MCP server.

## User stories

- As the operator, I want to know when the service is down or failing, so that I find out before the club does.

## Business rules

1. Alert on: gateway down, GitHub App calls failing, content sync stuck on an old commit.
2. Usage counts are aggregate (tool calls, proposals); no reader is tracked.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::gateway::content_sync`](../gateway/content_sync.md): Content sync
