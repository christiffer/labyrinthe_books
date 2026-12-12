# Abuse controls

`labyrinthe::books::gateway::abuse_controls`

| | |
| --- | --- |
| Status | Planned · Read MCP |
| Parent | [`labyrinthe::books::gateway`](../README.md) |
| Sub-features | [`labyrinthe::books::gateway::abuse_controls::rate_limits`](rate_limits.md)<br>[`labyrinthe::books::gateway::abuse_controls::contribution_limits`](contribution_limits.md) |

## Overview

Limits that keep the service usable: rate limits for everyone, and later limits on contributions.

## User stories

- As the operator, I want a runaway client or script slowed down, so that the service stays up for everyone.

## Business rules

1. Every limit is a setting; the numbers in the sub-features are defaults.
2. A limit answers with a clear message and when to retry.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::gateway::api`](../api.md): Gateway API
