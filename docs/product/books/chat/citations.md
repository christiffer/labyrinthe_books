---
fqn: labyrinthe::books::chat::citations
title: Citations
status: planned
milestone: rules_in_chat
uses:
  - labyrinthe::books::site
  - labyrinthe::books::content::cross_references::on_the_site
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Citations

`labyrinthe::books::chat::citations`

| | |
| --- | --- |
| Status | Planned · Rules in chat |
| Parent | [`labyrinthe::books::chat`](README.md) |

## Overview

Everything an assistant is given carries the rule's link on the site and its edition, and the assistant is asked to quote and link what it relies on.

## User stories

- As a player, I want a link to the rule behind an answer, so that I can read it myself.
- As a member of the rules committee, I want assistants to say when the books don't cover a question, so that a guess isn't passed off as a rule.

## Business rules

1. Every entry an assistant is given carries its link and its edition.
2. Assistants are asked to quote and link the rules they rely on, and to say when the books don't cover a question rather than guess.
3. When nothing matches a search, the service says so plainly, and says what it searched, so that an assistant doesn't take a narrow search as proof that a rule doesn't exist.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::site`](../site/README.md): Web site
- [`labyrinthe::books::content::cross_references::on_the_site`](../content/cross_references/on_the_site.md): References on the site

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
