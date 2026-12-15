---
fqn: labyrinthe::books::chat::reading
title: Reading an entry
status: planned
milestone: rules_in_chat
uses:
  - labyrinthe::books::content::entries
  - labyrinthe::books::content::shared_content
  - labyrinthe::books::print
  - labyrinthe::books::site
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Reading an entry

`labyrinthe::books::chat::reading`

| | |
| --- | --- |
| Status | Planned · Rules in chat |
| Parent | [`labyrinthe::books::chat`](README.md) |

## Overview

The assistant reads any heading, spell, ability or other entry in full, as the books print it, with the books it appears in, its link on the site and its page in each printed book.

## User stories

- As a player, I want answers based on the whole entry, so that a condition in its last line isn't missed.

## Business rules

1. An entry is given in full, never cut short.
2. An entry that several books print says which books print it. *So far, only where they print it word for word the same.*
3. A name that doesn't match an entry exactly offers the closest ones.
4. Every entry carries its page in each printed book that has it. *So far, only its page in its own book.*

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::entries`](../content/entries/README.md): Structured entries
- [`labyrinthe::books::content::shared_content`](../content/shared_content.md): Shared content
- [`labyrinthe::books::print`](../print/README.md): Printed books
- [`labyrinthe::books::site`](../site/README.md): Web site

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::suggestions::in_chat`](../suggestions/in_chat.md): Suggesting in chat (planned: Suggestions)
