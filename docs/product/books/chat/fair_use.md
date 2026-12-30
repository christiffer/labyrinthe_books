---
fqn: labyrinthe::books::chat::fair_use
title: Fair use
status: planned
milestone: rules_in_chat
uses: []
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Fair use

`labyrinthe::books::chat::fair_use`

| | |
| --- | --- |
| Status | Planned · Rules in chat |
| Parent | [`labyrinthe::books::chat`](README.md) |

## Overview

Limits on how much one source of requests, and the service as a whole, can be asked in a short time, so that one heavy user, or a program, can't slow the service down for everyone else.

## User stories

- As a player, I want the service to stay quick when others use it heavily, so that my questions are still answered.

## Business rules

1. The limits are generous enough for a room of players asking questions at once, and stop only floods of requests.
2. When a limit is reached, the answer says when to try again.
3. To apply the limits, only short-lived counts of requests are kept.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
