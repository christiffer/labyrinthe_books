# MCP authorization

`labyrinthe::books::mcp::auth`

| | |
| --- | --- |
| Status | Planned · Suggestions |
| Parent | [`labyrinthe::books::mcp`](README.md) |

## Overview

A second endpoint, `/mcp/contribute`, with the read tools and the write tools, behind OAuth 2.1 as the MCP authorization specification describes: the gateway is the authorization server (with dynamic client registration, which claude.ai uses), and the person signs in with Google.

## User stories

- As a contributor, I want to connect the contribute connector once with my Google account, so that Claude can submit suggestions as me.

## Business rules

1. Token scope `contribute`; tokens follow the session rules.
2. Two endpoints because an MCP connection is either signed in or not: a reader shouldn't face a sign-in, a contributor needs one.
3. Anyone can connect. Until they accept the terms they can use the read and preview tools, and the other write tools say what is missing.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::identity::login`](../identity/login/README.md): Sign-in
- [`labyrinthe::books::identity::sessions`](../identity/sessions.md): Sessions
- [`labyrinthe::books::mcp::server`](server.md): MCP endpoint

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::mcp::write`](write/README.md): Write tools
