---
fqn: labyrinthe::books::suggestions::in_chat
title: Suggesting in chat
status: planned
milestone: suggestions
uses:
  - labyrinthe::books::chat::reading
  - labyrinthe::books::chat::connecting
  - labyrinthe::books::suggestions::accounts
  - labyrinthe::books::suggestions::filing
  - labyrinthe::books::suggestions::what_can_be_changed
  - labyrinthe::books::suggestions::before_sending
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Suggesting in chat

`labyrinthe::books::suggestions::in_chat`

| | |
| --- | --- |
| Status | Planned · Suggestions |
| Parent | [`labyrinthe::books::suggestions`](README.md) |

## Overview

A contributor whose assistant is connected to the books describes the change they want, and the assistant drafts it against the text as the books print it, shows them the result and sends it once they agree.

## User stories

- As a contributor, I want to describe a fix in my own words in chat, so that the assistant does the editing.
- As a contributor, I want to see exactly what my suggestion changes before it is sent, so that nothing goes in that I didn't mean.

## Business rules

1. Nothing is sent until the contributor has seen the change and agreed to it. The service asks them itself, in the chat where their assistant allows it, or else with a link they open to confirm; the assistant can't agree for them.
2. The assistant changes only the passages the contributor asked about.
3. A report is shown to the contributor and agreed in the same way before it is sent.
4. A suggestion or report that isn't sent is forgotten after an hour.
5. The service asks in the chat only through assistants it knows; with any other, the contributor confirms with the link.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::chat::reading`](../chat/reading.md): Reading an entry (planned: Rules in chat)
- [`labyrinthe::books::chat::connecting`](../chat/connecting.md): Connecting an assistant (planned: Rules in chat)
- [`labyrinthe::books::suggestions::accounts`](accounts/README.md): Contributor accounts (planned: Suggestions)
- [`labyrinthe::books::suggestions::filing`](filing.md): Filing for the committee (planned: Suggestions)
- [`labyrinthe::books::suggestions::what_can_be_changed`](what_can_be_changed.md): What can be changed (planned: Suggestions)
- [`labyrinthe::books::suggestions::before_sending`](before_sending.md): Checks before sending (planned: Suggestions)

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
