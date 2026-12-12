---
fqn: labyrinthe::books::content::catalogue::groups
title: Book groups
status: existing
uses: []
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Book groups

`labyrinthe::books::content::catalogue::groups`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::content::catalogue`](README.md) |

## Overview

The books sorted into named groups of books that belong together, such as the core rules, the class books and the source books. Each group has a name, a short description and its books in reading order, and the groups themselves are in order, so the catalogue reads group by group.

## User stories

- As a new player, I want the books grouped by what they are for, so that I can tell the rules I need to play from the background I can read later.
- As a player of one kind of character, I want the class books together, so that I can find my class's book among them.
- As a member of the rules committee, I want to decide which group a book belongs in and the order of the groups, so that the catalogue reflects how the club presents its rules.

## Business rules

1. Every book belongs to exactly one group; a book in no group, or in two, is an error.
2. A group has a name, a short description and at least one book.
3. The groups are in a set order, and the books within a group are in a set order; together they give the catalogue's reading order.
4. Groups are one level deep: a group holds books, not other groups.
5. Moving a book to another group, or renaming or reordering groups, changes no book's content.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::site::navigation`](../../site/navigation.md): Navigation
- [`labyrinthe::books::conversion::new_book`](../../conversion/new_book.md): Starting a book
