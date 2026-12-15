---
fqn: labyrinthe::books::suggestions::limits
title: Limits
status: planned
milestone: suggestions
uses:
  - labyrinthe::books::suggestions::accounts
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Limits

`labyrinthe::books::suggestions::limits`

| | |
| --- | --- |
| Status | Planned · Suggestions |
| Parent | [`labyrinthe::books::suggestions`](README.md) |

## Overview

Each account can send only so many suggestions and reports a day, a new account fewer, and there is a total for everyone together, so that a mistake or misuse can't flood the committee.

## User stories

- As a member of the rules committee, I want a cap on suggestions per account, so that a runaway assistant can't send hundreds.
- As a member of the rules committee, I want a total for everyone together, so that many new accounts can't flood the list.
- As a player at an event, I want suggesting to keep working when many players share the venue's connection, so that we can all suggest at once.

## Business rules

1. An account sends at most 20 suggestions and reports in any day; in its first week, at most 3.
2. Suggestions and reports from everyone together stop at a total for any 24 hours, set by the rules committee.
3. A contributor who reaches either limit is told which, and when they can send again.
4. Requests from one connection to the suggesting pages are limited too, so that no one can overload the service; the limits are generous enough for a room of players sharing one connection, and the live preview never uses up what sending needs.
5. A contributor whose connection is over those limits is shown a page that says, in plain words, to wait a minute and try again; what they typed stays on the page.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::suggestions::accounts`](accounts/README.md): Contributor accounts (planned: Suggestions)

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
