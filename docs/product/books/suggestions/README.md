---
fqn: labyrinthe::books::suggestions
title: Suggestions
status: planned
milestone: suggestions
planned_changes: [word]
order: [accounts, what_can_be_changed, before_sending, in_chat, on_the_site, in_word, reporting_problems, becoming_a_proposal, limits]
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
| Status | Planned · Suggestions · changes planned in Suggesting in Word |
| Parent | [`labyrinthe::books`](../README.md) |
| Sub-features | [`labyrinthe::books::suggestions::accounts`](accounts/README.md)<br>[`labyrinthe::books::suggestions::what_can_be_changed`](what_can_be_changed.md)<br>[`labyrinthe::books::suggestions::before_sending`](before_sending.md)<br>[`labyrinthe::books::suggestions::in_chat`](in_chat.md)<br>[`labyrinthe::books::suggestions::on_the_site`](on_the_site.md)<br>[`labyrinthe::books::suggestions::in_word`](in_word/README.md)<br>[`labyrinthe::books::suggestions::reporting_problems`](reporting_problems.md)<br>[`labyrinthe::books::suggestions::becoming_a_proposal`](becoming_a_proposal.md)<br>[`labyrinthe::books::suggestions::limits`](limits.md) |

## Overview

Anyone can suggest a change to the wording of the rules, from their chat assistant or beside an entry on the site, or report a problem they can't fix themselves. Each suggestion becomes a proposal that the rules committee reviews like any other: the committee alone decides what goes into the books.

## User stories

- As a player, I want to suggest a fix where I spot the problem, so that I don't have to learn the committee's tools.
- As a member of the rules committee, I want suggestions to arrive as ordinary proposals, so that I review them the way I review everything else.

## Business rules

1. Anyone with an account can suggest a change; only the rules committee accepts one.
2. A suggestion never changes the books by itself.
3. Contributors aren't sent updates: they follow a suggestion, if they want to, from the link they are given.
4. *Planned in Suggesting in Word:* A contributor can also suggest changes by editing a downloaded Word document.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::review`](../review/README.md): Change review

## Depends on

Features that must be delivered before it can be.

- [`labyrinthe::books::site`](../site/README.md): Web site

## Used by

Features that use or depend on this one.

None.
