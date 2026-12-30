---
fqn: labyrinthe::books::suggestions::what_can_be_changed
title: What can be changed
status: planned
milestone: suggestions
uses:
  - labyrinthe::books::content::entries
  - labyrinthe::books::content::writing
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# What can be changed

`labyrinthe::books::suggestions::what_can_be_changed`

| | |
| --- | --- |
| Status | Planned · Suggestions |
| Parent | [`labyrinthe::books::suggestions`](README.md) |

## Overview

A suggestion changes words: an entry's text and its parts (a spell's range, a class's description, a level's life) and the text sections of a chapter. The structure of the books and their look are for the rules committee.

## User stories

- As a contributor, I want to change just the words I think are wrong, so that I don't need to understand how the books are put together.

## Business rules

1. A suggestion can change the wording of an entry, a part of an entry, or a text section, with bold and italics, and an entry's values: its costs, life, ranges and the cells of its tables.
2. A suggestion can't add, remove, move or rename a book, chapter or entry, change a table's column headings or the fixed labels entries share, or change how the books look.
3. A suggestion can rename a section heading within a text section. Pointers to it keep working, and when other text points to it, the contributor is told which, since that wording still names the old heading.
4. A passage set into a chapter's layout, rather than kept as text, can only be reported as a problem.
5. Pointers to other passages, runes and text another book shares into a passage stay as they are: a suggestion changes the words around them, and a pointer's own words.
6. A suggestion can't empty a part or remove a heading: to have something taken out, the contributor reports it as a problem.
7. A suggestion can't add more than about a page of text to a part: a longer addition is a report, for the committee to write.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::entries`](../content/entries/README.md): Structured entries
- [`labyrinthe::books::content::writing`](../content/writing.md): Plain-text writing

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::suggestions::in_chat`](in_chat.md): Suggesting in chat (planned: Suggestions)
- [`labyrinthe::books::suggestions::on_the_site`](on_the_site.md): Suggesting on the site (planned: Suggestions)
