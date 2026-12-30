---
fqn: labyrinthe::books::content::cross_references::on_the_site
title: References on the site
status: existing
uses: []
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# References on the site

`labyrinthe::books::content::cross_references::on_the_site`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::content::cross_references`](README.md) |

## Overview

On the web site, every reference is a link, to the same book or to another one.

## User stories

- As a reader on the site, I want a reference to be a link, so that one tap takes me to the rule.

## Business rules

1. Every reference to a book on the site is a link, within the book or across books.
2. A reference to a book not on the site yet becomes a link when the book arrives.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::content::cross_references::in_chat`](in_chat.md): References in chat (planned: Rules in chat)
- [`labyrinthe::books::site`](../../site/README.md): Web site
- [`labyrinthe::books::chat::citations`](../../chat/citations.md): Citations (planned: Rules in chat)
