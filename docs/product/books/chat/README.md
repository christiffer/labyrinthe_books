---
fqn: labyrinthe::books::chat
title: Rules in chat
status: planned
milestone: rules_in_chat
planned_changes: [suggestions]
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
| Status | Planned · Rules in chat · changes planned in Suggestions |
| Parent | [`labyrinthe::books`](../README.md) |
| Sub-features | [`labyrinthe::books::chat::connecting`](connecting.md)<br>[`labyrinthe::books::chat::finding`](finding.md)<br>[`labyrinthe::books::chat::reading`](reading.md)<br>[`labyrinthe::books::chat::browsing`](browsing.md)<br>[`labyrinthe::books::chat::editions`](editions.md)<br>[`labyrinthe::books::chat::citations`](citations.md)<br>[`labyrinthe::books::chat::fair_use`](fair_use.md)<br>[`labyrinthe::books::chat::availability`](availability.md)<br>[`labyrinthe::books::chat::freshness`](freshness.md) |

## Overview

Players connect their chat assistant (Claude, or another that can connect to outside services) to the rulebooks and ask about the rules in their own words. The assistant looks the rules up in the books themselves and quotes and links them, rather than answering from memory.

## User stories

- As a player, I want to ask my chat assistant about a rule, so that I get an answer without searching the books.
- As a player, I want the assistant's answer to quote and link the rule it relies on, so that I can check it.
- As a member of the rules committee, I want assistants to answer from the published rules, so that players aren't misled by an assistant's guesses.

## Business rules

1. The service needs no account or sign-in of its own. A player's assistant may need its own account or plan, on its vendor's terms. *Planned in Suggestions:* Reading still needs no account; sending a suggestion or a report does, through a second address that asks the contributor to sign in.
2. The assistant is given the rules in the books' own words, with their emphasis, tables and references; what the books show only as a picture is given as a link to it. It can't change them. *Planned in Suggestions:* It can send a contributor's suggestion to the rules committee, which decides.
3. The assistant is given the glossary with the rules, so that it doesn't "correct" a term that is right.
4. The books and the web site keep working whether or not the chat service does.
5. The rules are given to chat assistants only with The Labyrinthe Club's agreement, as the owner of the rules' copyright. Its acceptance is enough to build and test the service privately; the service opens to players only once that agreement is formal, and closes if the Club withdraws it.
6. Players pay nothing to use the service.
7. The questions players ask and the searches made for them are never kept. *Planned in Suggestions:* A suggestion or report a contributor chooses to send is kept, on the committee's public list.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::glossary`](../content/glossary.md): Glossary

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
