# Server instructions

`labyrinthe::books::mcp::instructions`

| | |
| --- | --- |
| Status | Planned · Read MCP · changes planned in Suggestions |
| Parent | [`labyrinthe::books::mcp`](README.md) |

## Overview

The MCP server's instructions and a `labyrinthe://conventions` resource: how the rules are organised (books, entries, slugs), the editions, how to cite, and the glossary's purpose.

## User stories

- As an assistant, I want to know how the books fit together and how to cite them, so that my answers are accurate and checkable.

## Business rules

1. Kept in the repository beside the server, reviewed like code, and written from `CLAUDE.md` and `GLOSSARY.md`.
2. Tells the assistant to quote and link the entries it relies on and to name the edition.
3. *Planned in Suggestions:* On `/mcp/contribute` they add the editing conventions: references, Markdown escapes, the glossary, preview before proposing, and rules problems go to issues.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::mcp::server`](server.md): MCP endpoint
- [`labyrinthe::books::mcp::write`](write/README.md): Write tools
