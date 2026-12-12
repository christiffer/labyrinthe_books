---
fqn: labyrinthe::books::site::navigation
title: Navigation
status: existing
planned_changes: [word]
uses:
  - labyrinthe::books::print::cover
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Navigation

`labyrinthe::books::site::navigation`

| | |
| --- | --- |
| Status | Existing · changes planned in Suggesting in Word |
| Parent | [`labyrinthe::books::site`](README.md) |

## Overview

A list of the books, a page per book with its cover, its download and its chapters, and a page per chapter with its sections, always within reach, on a phone too.

## User stories

- As a reader, I want to move between books and chapters easily, so that I can find a rule.

## Business rules

1. From any page the reader can reach any book, and any section of the chapter they are reading.
2. *Planned in Suggesting in Word:* Each book's page offers the book as a Word document, for suggesting changes.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::print::cover`](../print/cover.md): Cover

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::site::search`](search.md): Search
