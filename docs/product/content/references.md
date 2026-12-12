# References

`labyrinthe::books::content::references`

| | |
| --- | --- |
| Status | Existing · changes planned in Suggestions |
| Parent | [`labyrinthe::books::content`](README.md) |

## Overview

Every heading, power and post-8th ability is a target `<book>:<slug>`; prose links to it with `#slug` or `#book:slug`. A reference to a missing target fails the build (#36).

## User stories

- As a reader, I want "see Stackable Glyphs" to take me to it, so that I can follow the rules across sections and books.

## Business rules

1. Slugs are derived from titles, so renaming a title renames its target.
2. `devbox run targets` lists a book's targets.
3. *Planned in Suggestions:* A suggestion that links to a missing target, or renames one that others reference, is caught before its PR is opened.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::content::index`](index/README.md): Content index
- [`labyrinthe::books::content::index::entries`](index/entries.md): Entries
- [`labyrinthe::books::mcp::read::find_references`](../mcp/read/find_references.md): find_references
- [`labyrinthe::books::gateway::proposals::validate::references`](../gateway/proposals/validate/references.md): Reference check
