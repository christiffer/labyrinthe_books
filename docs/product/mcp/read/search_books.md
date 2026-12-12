# search_books

`labyrinthe::books::mcp::read::search_books`

| | |
| --- | --- |
| Status | Planned · Phase 2 · Read |
| Parent | [`labyrinthe::books::mcp::read`](README.md) |

## Overview

Full-text search across the books: `query`, optional `book` and `kind` filters, returning entries with title, slug, snippet and site URL.

## User stories

- As a player, I want to ask about a rule without knowing which book it's in, so that the assistant finds it for me.

## Business rules

1. At most 20 results per call (`limit`), with a cursor for more.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::gateway::search`](../../gateway/search.md): Search

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
