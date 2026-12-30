---
fqn: labyrinthe::books::chat::editions
title: Released rules
status: planned
milestone: rules_in_chat
uses:
  - labyrinthe::books::releases
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Released rules

`labyrinthe::books::chat::editions`

| | |
| --- | --- |
| Status | Planned · Rules in chat |
| Parent | [`labyrinthe::books::chat`](README.md) |

## Overview

An assistant answers from the released rules, the edition players play by, and only from them. Changes accepted since the last release stay out of chat until they are released.

## User stories

- As a player, I want answers from the rules in force, so that I don't play by a change that hasn't been released.

## Business rules

1. Assistants are given only released editions, never changes that haven't been released.
2. Assistants are given the latest released edition. For up to 24 hours after a release they may still be given the one before it (see Freshness).
3. A trial release never reaches chat.
4. Every entry an assistant is given says which edition it comes from.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::releases`](../releases/README.md): Releases

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
