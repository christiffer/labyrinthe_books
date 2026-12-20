---
fqn: labyrinthe::books
title: Labyrinthe rulebooks
status: existing
planned_changes: [rules_in_chat, suggestions, draft_rules]
order: [content, presentation, print, site, chat, review, suggestions, draft_rules, releases, conversion]
uses: []
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Labyrinthe rulebooks

`labyrinthe::books`

| | |
| --- | --- |
| Status | Existing · changes planned in Rules in chat · changes planned in Suggestions · changes planned in Draft rules and review documents |
| Parent | [`labyrinthe`](../README.md) |
| Sub-features | [`labyrinthe::books::content`](content/README.md)<br>[`labyrinthe::books::presentation`](presentation/README.md)<br>[`labyrinthe::books::print`](print/README.md)<br>[`labyrinthe::books::site`](site/README.md)<br>[`labyrinthe::books::chat`](chat/README.md)<br>[`labyrinthe::books::review`](review/README.md)<br>[`labyrinthe::books::suggestions`](suggestions/README.md)<br>[`labyrinthe::books::draft_rules`](draft_rules/README.md)<br>[`labyrinthe::books::releases`](releases/README.md)<br>[`labyrinthe::books::conversion`](conversion/README.md) |

## Overview

The Labyrinthe rulebooks as one product: the rules, kept as editable sources, and the printed books and web site made from them. Anyone may propose a change; the rules committee decides what is published.

## User stories

- As a player, I want the current rules in a form I can read and search, so that I can play by them.
- As a member of the rules committee, I want every proposed change shown to me as it will read before I accept it, so that nothing changes the rules without review.
- As a contributor, I want to propose a change to the rules without being a programmer, so that the books improve from the people who play.

## Business rules

1. There is one source of truth for the rules; the books and the web site are always made from it, never edited by hand.
2. Every change is proposed, previewed and reviewed before it is published.
3. The rules content stays © The Labyrinthe Club Ltd.
4. *Planned in Rules in chat:* The rules can also be read through a chat assistant, from the same source as the books and the site.
5. *Planned in Suggestions:* Anyone with an account can suggest a change to the wording of the rules; the rules committee decides what is accepted.
6. *Planned in Draft rules and review documents:* New rules are drafted in the books' own form and approved by the Labyrinthe Club before they join a book.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
