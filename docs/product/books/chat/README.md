---
fqn: labyrinthe::books::chat
title: Rules in chat
status: planned
milestone: rules_in_chat
order: [connecting, finding, reading, browsing, editions, citations, fair_use, availability, freshness]
uses:
  - labyrinthe::books::content::glossary
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Rules in chat

`labyrinthe::books::chat`

| | |
| --- | --- |
| Status | Planned · Rules in chat |
| Parent | [`labyrinthe::books`](../README.md) |
| Sub-features | [`labyrinthe::books::chat::connecting`](connecting.md)<br>[`labyrinthe::books::chat::finding`](finding.md)<br>[`labyrinthe::books::chat::reading`](reading.md)<br>[`labyrinthe::books::chat::browsing`](browsing.md)<br>[`labyrinthe::books::chat::editions`](editions.md)<br>[`labyrinthe::books::chat::citations`](citations.md)<br>[`labyrinthe::books::chat::fair_use`](fair_use.md)<br>[`labyrinthe::books::chat::availability`](availability.md)<br>[`labyrinthe::books::chat::freshness`](freshness.md) |

## Overview

Players connect their chat assistant (Claude, or another that can connect to outside services) to the rulebooks and ask about the rules in their own words. The assistant looks the rules up in the books themselves and quotes and links them, rather than answering from memory.

## User stories

- As a player, I want to ask my chat assistant about a rule, so that I get an answer without searching the books.
- As a player, I want the assistant's answer to quote and link the rule it relies on, so that I can check it.
- As a member of the rules committee, I want assistants to answer from the published rules, so that players aren't misled by an assistant's guesses.

## Business rules

1. Reading the rules through an assistant needs no account.
2. The assistant is given the rules exactly as the books print them, and can't change them.
3. The assistant is given the glossary with the rules, so that it doesn't "correct" a term that is right.
4. The books and the web site keep working whether or not the chat service does.
5. The rules are given to chat assistants only with The Labyrinthe Club's agreement, as the owner of the rules' copyright.
6. The Labyrinthe Club runs the service, on its own equipment, at no cost to players.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::glossary`](../content/glossary.md): Glossary

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
