# Search

`labyrinthe::books::gateway::search`

| | |
| --- | --- |
| Status | Planned · Phase 2 · Read |
| Parent | [`labyrinthe::books::gateway`](README.md) |

## Overview

Full-text search over the entries of an edition (SQLite FTS5 or similar), with filters by book and kind.

## User stories

- As a player asking "what does Cold Rage do?", I want the right entry found even if I misremember the wording, so that I get the rule, not a list of pages.

## Business rules

1. Rebuilt with each index; ranked by relevance with titles weighted above text.
2. Results give the entry, a snippet and its site URL; never more than the entry's own text.
3. Search terms aren't logged with any identity.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::index::entries`](../content/index/entries.md): Entries
- [`labyrinthe::books::gateway::content_sync`](content_sync.md): Content sync

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::mcp::read::search_books`](../mcp/read/search_books.md): search_books
