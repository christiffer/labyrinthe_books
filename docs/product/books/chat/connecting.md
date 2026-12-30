---
fqn: labyrinthe::books::chat::connecting
title: Connecting an assistant
status: planned
milestone: rules_in_chat
planned_changes: [suggestions]
uses:
  - labyrinthe::books::site
  - labyrinthe::books::suggestions::accounts::sign_in
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Connecting an assistant

`labyrinthe::books::chat::connecting`

| | |
| --- | --- |
| Status | Planned · Rules in chat · changes planned in Suggestions |
| Parent | [`labyrinthe::books::chat`](README.md) |

## Overview

Anyone adds the rulebooks to their chat assistant once, from a web address given on the site. From then on the assistant can look the rules up in any conversation.

## User stories

- As a player, I want to connect my assistant in a few steps and without signing up for anything new, so that trying it costs me nothing.

## Business rules

1. Connecting needs only the address: no account with the service and nothing to pay it.
2. Any assistant that supports the open standard for connecting to outside services can connect, not only one vendor's.
3. The site explains how to connect, step by step for the most common assistants.
4. The steps on the site say which assistants and plans can connect, and are checked when the assistants change them.
5. *Planned in Suggestions:* To suggest changes from chat, a contributor connects a second address, which asks them to sign in; the address for reading still needs no account.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::site`](../site/README.md): Web site
- [`labyrinthe::books::suggestions::accounts::sign_in`](../suggestions/accounts/sign_in.md): Signing in (planned: Suggestions)

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::suggestions::in_chat`](../suggestions/in_chat.md): Suggesting in chat (planned: Suggestions)
