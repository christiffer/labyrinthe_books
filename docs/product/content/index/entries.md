# Entries

`labyrinthe::books::content::index::entries`

| | |
| --- | --- |
| Status | Planned · Read MCP · changes planned in Suggestions |
| Parent | [`labyrinthe::books::content::index`](README.md) |

## Overview

One entry per reference target: slug, title, kind (heading, power, post-8th ability, class, race, …), book, parent heading, rendered text, outgoing references, site URL and PDF page.

## User stories

- As a reader asking a chat assistant about a rule, I want the answer to come from the exact entry with a link to it, so that I can check it.

## Business rules

1. Keyed by `<book>:<slug>`, the same labels as references.
2. `text` is the rendered text as Markdown (what the reader sees, includes resolved).
3. `references` lists outgoing targets; incoming ones are derived when loading.
4. `site_url` is the entry's anchor on the site; `pdf_page` its page in the book's PDF.
5. *Planned in Suggestions:* Each entry lists the units it is made of (`units`). An entry with none, such as prose written directly in a Typst chapter, can be reported but not edited.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::references`](../references.md): References
- [`labyrinthe::books::content::index::units`](units/README.md): Units. Planned in Suggestions.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::gateway::search`](../../gateway/search.md): Search
- [`labyrinthe::books::mcp::read::list_books`](../../mcp/read/list_books.md): list_books
- [`labyrinthe::books::mcp::read::get_book_outline`](../../mcp/read/get_book_outline.md): get_book_outline
- [`labyrinthe::books::mcp::read::get_entry`](../../mcp/read/get_entry.md): get_entry
- [`labyrinthe::books::mcp::read::find_references`](../../mcp/read/find_references.md): find_references
- [`labyrinthe::books::content::index::units`](units/README.md): Units
- [`labyrinthe::books::gateway::proposals::validate::references`](../../gateway/proposals/validate/references.md): Reference check
