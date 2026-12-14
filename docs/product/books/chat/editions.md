---
fqn: labyrinthe::books::chat::editions
title: Released and upcoming rules
status: planned
milestone: rules_in_chat
uses:
  - labyrinthe::books::releases
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Released and upcoming rules

`labyrinthe::books::chat::editions`

| | |
| --- | --- |
| Status | Planned · Rules in chat |
| Parent | [`labyrinthe::books::chat`](README.md) |

## Overview

An assistant answers from the released rules, the edition players play by. On request it reads the rules as they stand with the changes accepted since that release, and says what has changed.

## User stories

- As a player, I want answers from the rules in force, so that I don't play by a change that hasn't been released.
- As a member of the rules committee, I want to ask about accepted changes before releasing them, so that I can check how they read.

## Business rules

1. The released edition is the default.
2. Every entry an assistant is given says which edition it comes from, released or upcoming.
3. Where the upcoming text of an entry differs from the released one, the assistant is told so.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::releases`](../releases/README.md): Releases

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
