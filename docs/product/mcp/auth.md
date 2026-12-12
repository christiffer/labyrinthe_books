# MCP authorization

`labyrinthe::books::mcp::auth`

| | |
| --- | --- |
| Status | Planned · Phase 3 · Contribute |
| Parent | [`labyrinthe::books::mcp`](README.md) |

## Overview

OAuth 2.1 for `/mcp/contribute` as the MCP authorization specification describes: the gateway is the authorization server (with dynamic client registration, which claude.ai uses), and the person signs in with Google.

## User stories

- As a contributor, I want to connect the contribute connector once with my Google account, so that Claude can submit suggestions as me.

## Business rules

1. Token scope `contribute`; tokens follow the session rules.
2. Anyone can connect. Until they accept the terms (or, in approval mode, are approved) they can use read and preview tools, and write tools say what is missing.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::identity::login`](../identity/login/README.md): Sign-in
- [`labyrinthe::books::identity::sessions`](../identity/sessions.md): Sessions
- [`labyrinthe::books::identity::access`](../identity/access.md): Contributor access

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::mcp::write`](write/README.md): Write tools
