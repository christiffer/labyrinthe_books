# Content index

`labyrinthe::books::content::index`

| | |
| --- | --- |
| Status | Planned · Read MCP |
| Parent | [`labyrinthe::books::content`](../README.md) |
| Sub-features | [`labyrinthe::books::content::index::entries`](entries.md)<br>[`labyrinthe::books::content::index::editions`](editions.md)<br>[`labyrinthe::books::content::index::publish`](publish.md)<br>[`labyrinthe::books::content::index::units`](units/README.md) |

## Overview

A machine-readable index of every book at a given commit: each reference target as an entry (title, kind, books, rendered text, site URL). It is what the read tools search.

## User stories

- As the MCP server, I want every entry's text, links and location as data, so that I can show and search the rules without understanding Typst.

## Business rules

1. Built by a script (`devbox run index`, to add) into `build/content-index.json`, with the commit SHA it was built from.
2. Built from what the books render (Typst `query` over metadata the components emit), not by parsing sources separately, so the index can't drift from the books.
3. Deterministic: the same commit gives byte-identical output.
4. The index is code (GPL side); the text it contains stays © the club, like the site.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::build::toolchain`](../../build/toolchain/README.md): Toolchain. The pinned Typst runs the queries.
- [`labyrinthe::books::content::references`](../references.md): References. Entries are the reference targets.

## Depends on

Features that must be delivered before it can be.

- [`labyrinthe::books::content::data_files`](../data_files.md): Data files
- [`labyrinthe::books::content::references`](../references.md): References

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::ci::check`](../../ci/check.md): Check
- [`labyrinthe::books::gateway::content_sync`](../../gateway/content_sync.md): Content sync
- [`labyrinthe::books::site::pages::unit_markers`](../../site/pages/unit_markers.md): Unit markers
