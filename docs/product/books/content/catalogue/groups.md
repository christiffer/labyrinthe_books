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

The books sorted into named groups of books that belong together: the core rules, the class books, the guilds and faiths, the source books and the supplements. Each group has a name and its books in reading order, and the groups themselves are in order, so the catalogue reads group by group.

## User stories

- As a player, I want the books grouped by kind, such as the class books or the source books, so that I can find the one I need among many.
- As a new player, I want the core rules in a group of their own, so that I can tell the books I need to play from those I can read later.
- As a member of the rules committee, I want to decide which group a book belongs in and the order of the groups, so that the catalogue reflects how the club presents its rules.

## Business rules

1. Every book belongs to exactly one group; a book in no group, or in two, is an error.
2. A group has a name, no two groups share one, and every group has at least one book.
3. The groups are in a set order, and so are the books within each group; together they give the catalogue's order.
4. Groups are one level deep: a group holds books, not other groups.
5. Moving a book to another group, or renaming or reordering groups, changes no book's content.
6. A new book joins the last group until a contributor moves it to the group it belongs in.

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
