---
fqn: labyrinthe::books::chat::finding
title: Finding rules
status: planned
milestone: rules_in_chat
uses:
  - labyrinthe::books::content::entries
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Finding rules

`labyrinthe::books::chat::finding`

| | |
| --- | --- |
| Status | Planned · Rules in chat |
| Parent | [`labyrinthe::books::chat`](README.md) |

## Overview

The assistant searches every book at once for the words a player used, and can narrow the search to one book or to one kind of entry, such as spells or classes.

## User stories

- As a player, I want the assistant to find a rule when I only half remember its name, so that I get the right one.
- As a player, I want to search within one book or one kind of entry, so that a common word doesn't bury what I'm after.

## Business rules

1. Every book on the site can be searched.
2. An entry's name counts for more than words in its text.
3. Searches aren't kept (see Rules in chat).

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::entries`](../content/entries/README.md): Structured entries

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
