---
fqn: labyrinthe::books::chat::availability
title: Availability
status: planned
milestone: rules_in_chat
planned_changes: [one_site]
uses: []
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Availability

`labyrinthe::books::chat::availability`

| | |
| --- | --- |
| Status | Planned · Rules in chat · changes planned in One site |
| Parent | [`labyrinthe::books::chat`](README.md) |

## Overview

Assistants' lookups work whenever a player needs them. Availability is measured by one indicator with a target, so that "works" means the same to everyone.

## User stories

- As a player at a game, I want lookups to work when I need them, so that I can rely on the assistant at the table.
- As a product owner, I want a target for availability, so that I know whether the service is reliable enough.

## Business rules

1. Measure: the share of lookups answered without error within 2 seconds, as players' assistants reach the service, checked every few minutes from outside it. A lookup is one request an assistant makes, such as a search or reading an entry. The service being too busy to answer counts as a failure; a player's requests refused for going over their fair use don't count either way.
2. Target: at least 99% of lookups, over any 28 days.
3. The figure for the last 28 days is reported every month, and an outage is reported as it happens.
4. When the service is down, the books and the web site are unaffected. *Planned in One site:* A fault in the service still leaves the web site unaffected, but the two share the place that serves them, and when that place is down both are down.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
