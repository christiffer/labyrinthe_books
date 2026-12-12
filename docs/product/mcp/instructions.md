# Server instructions

`labyrinthe::books::mcp::instructions`

| | |
| --- | --- |
| Status | Planned · Phase 2 · Read |
| Parent | [`labyrinthe::books::mcp`](README.md) |

## Overview

The MCP server's instructions and a `labyrinthe://conventions` resource: how the rules are organised, the edition rules, and the conventions an assistant needs to edit well (references, Markdown escapes, glossary, rules problems go to issues).

## User stories

- As an assistant, I want the repository's conventions with the tools, so that my proposals are right first time.

## Business rules

1. Written from `CLAUDE.md` and `GLOSSARY.md` and kept in the repository beside the server, reviewed like code.
2. Tells the assistant to quote and link entries, to name the edition, and to preview before proposing.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::mcp::server`](server.md): MCP endpoints
