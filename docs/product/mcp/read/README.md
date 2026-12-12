# Read tools

`labyrinthe::books::mcp::read`

| | |
| --- | --- |
| Status | Planned · Phase 2 · Read |
| Parent | [`labyrinthe::books::mcp`](../README.md) |
| Sub-features | [`labyrinthe::books::mcp::read::list_books`](list_books.md)<br>[`labyrinthe::books::mcp::read::get_book_outline`](get_book_outline.md)<br>[`labyrinthe::books::mcp::read::search_books`](search_books.md)<br>[`labyrinthe::books::mcp::read::get_entry`](get_entry.md)<br>[`labyrinthe::books::mcp::read::find_references`](find_references.md)<br>[`labyrinthe::books::mcp::read::get_glossary`](get_glossary.md)<br>[`labyrinthe::books::mcp::read::get_word_export`](get_word_export.md) |

## Overview

Tools for finding and reading the rules. All anonymous, all with an optional `edition` (`released` by default, or `main`).

## User stories

- As a player, I want an assistant that answers from the books and links to them, so that I can trust and check its answers.

## Business rules

None of its own; see its sub-features.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::gateway::api`](../../gateway/api.md): Gateway API
- [`labyrinthe::books::content::index::editions`](../../content/index/editions.md): Editions

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
