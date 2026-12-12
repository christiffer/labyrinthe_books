# Rate limits

`labyrinthe::books::gateway::abuse_controls::rate_limits`

| | |
| --- | --- |
| Status | Planned · Phase 2 · Read |
| Parent | [`labyrinthe::books::gateway::abuse_controls`](README.md) |

## Overview

How often anyone may call the gateway.

## User stories

- As the operator, I want a runaway client or script slowed down, so that the service stays up for everyone.

## Business rules

1. Anonymous reads: 60 requests per minute per IP.
2. Contributors: 20 proposals and 10 issues a day.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
