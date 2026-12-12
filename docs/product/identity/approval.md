# Contributor approval

`labyrinthe::books::identity::approval`

| | |
| --- | --- |
| Status | Planned · Phase 3 · Contribute |
| Parent | [`labyrinthe::books::identity`](README.md) |

## Overview

How a signed-in person becomes a contributor: in `approval` mode a maintainer approves each new sign-in; in `open` mode everyone who accepts the terms is one.

## User stories

- As a maintainer, I want to choose how open contributions are, so that we can start small and open up later.

## Business rules

1. Mode is a setting; `approval` is the default.
2. A pending person can read and preview but not submit; they see that they're awaiting approval.
3. Maintainers are told of pending requests (list in the gateway; email later).

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::identity::roles`](roles.md): Roles

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::mcp::auth`](../mcp/auth.md): MCP authorization
