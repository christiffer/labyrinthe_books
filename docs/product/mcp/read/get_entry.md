# get_entry

`labyrinthe::books::mcp::read::get_entry`

| | |
| --- | --- |
| Status | Planned · Read MCP |
| Parent | [`labyrinthe::books::mcp::read`](README.md) |

## Overview

One entry by `<book>:<slug>`: its text, kind, books it appears in, references in and out, site URL and PDF page.

## User stories

- As an assistant, I want the full entry, so that I can quote it accurately.

## Business rules

1. On `released`, also says whether `main` differs (changed since the release).
2. Unknown slugs return the closest matches, not just an error.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::index::entries`](../../content/index/entries.md): Entries

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
