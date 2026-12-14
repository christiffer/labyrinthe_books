---
fqn: labyrinthe::books::content::cross_references::in_chat
title: References in chat
status: planned
milestone: rules_in_chat
uses:
  - labyrinthe::books::content::cross_references::on_the_site
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# References in chat

`labyrinthe::books::content::cross_references::in_chat`

| | |
| --- | --- |
| Status | Planned · Rules in chat |
| Parent | [`labyrinthe::books::content::cross_references`](README.md) |

## Overview

Through a chat assistant, every reference to a rule in a book on the site is a link that the assistant can follow. The assistant can also ask what else points at a rule.

## User stories

- As a player, I want the assistant to follow "see Stackable Glyphs" for me, so that its answer includes the rule it depends on.
- As a member of the rules committee, I want to know what else refers to a rule, so that a change to it doesn't leave other rules inconsistent.

## Business rules

1. Every reference to a rule in a book on the site can be followed, within a book or across books. A reference to a book not converted yet, or to a publication outside the rulebooks, is plain text, as in the books.
2. What points at a rule is listed across every book.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::cross_references::on_the_site`](on_the_site.md): References on the site

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
