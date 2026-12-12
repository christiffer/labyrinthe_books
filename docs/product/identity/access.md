# Contributor access

`labyrinthe::books::identity::access`

| | |
| --- | --- |
| Status | Planned · Phase 3 · Contribute |
| Parent | [`labyrinthe::books::identity`](README.md) |

## Overview

Who may become a contributor. In `open` mode, the default, anyone who signs in and accepts the terms; in `approval` mode, which the committee can switch on if open contributions are abused, a committee member approves each new sign-in first.

## User stories

- As a player, I want to suggest a change the first time I sign in, so that a small fix doesn't wait for anyone's permission.
- As a member of the rules committee, I want to close the door to new accounts if we are flooded, so that the review queue stays manageable.

## Business rules

1. Mode is a setting; `open` is the default.
2. Switching to `approval` affects new sign-ins only; existing contributors keep their role.
3. In `approval` mode a pending person can read and preview but not submit, and sees that they are awaiting approval; the committee sees pending requests in the gateway (email later).

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::identity::roles`](roles.md): Roles

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::mcp::auth`](../mcp/auth.md): MCP authorization
