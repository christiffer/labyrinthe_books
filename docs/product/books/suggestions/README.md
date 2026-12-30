---
fqn: labyrinthe::books::suggestions
title: Suggestions
status: planned
milestone: suggestions
order: [accounts, what_can_be_changed, before_sending, in_chat, on_the_site, reporting_problems, filing, limits]
uses:
  - labyrinthe::books::review
depends_on:
  - labyrinthe::books::site
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Suggestions

`labyrinthe::books::suggestions`

| | |
| --- | --- |
| Status | Planned · Suggestions |
| Parent | [`labyrinthe::books`](../README.md) |
| Sub-features | [`labyrinthe::books::suggestions::accounts`](accounts/README.md)<br>[`labyrinthe::books::suggestions::what_can_be_changed`](what_can_be_changed.md)<br>[`labyrinthe::books::suggestions::before_sending`](before_sending.md)<br>[`labyrinthe::books::suggestions::in_chat`](in_chat.md)<br>[`labyrinthe::books::suggestions::on_the_site`](on_the_site.md)<br>[`labyrinthe::books::suggestions::reporting_problems`](reporting_problems.md)<br>[`labyrinthe::books::suggestions::filing`](filing.md)<br>[`labyrinthe::books::suggestions::limits`](limits.md) |

## Overview

Anyone can suggest a change to the wording of the rules, from their chat assistant or beside an entry on the site, or report a problem they can't fix themselves. Each suggestion or report is filed on the rules committee's list of work, marked with the books it is about, for the committee to take up or decline: the committee alone makes proposals and decides what goes into the books.

## User stories

- As a player, I want to suggest a fix where I spot the problem, so that I don't have to learn the committee's tools.
- As a member of the rules committee, I want suggestions to arrive on the list of work I already keep, sorted by book, so that I choose which to take up the way I choose everything else.

## Business rules

1. Anyone with an account can suggest a change; only the rules committee turns one into a proposal and accepts it.
2. A suggestion never changes the books by itself, and never becomes a proposal without the committee.
3. Contributors aren't sent updates: they follow a suggestion, if they want to, from the link they are given.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::review`](../review/README.md): Change review

## Depends on

Features that must be delivered before it can be.

- [`labyrinthe::books::site`](../site/README.md): Web site

## Used by

Features that use or depend on this one.

None.
