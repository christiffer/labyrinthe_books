---
fqn: labyrinthe::books::content::cross_references
title: Cross-references
status: existing
planned_changes: [rules_in_chat]
order: [in_print, on_the_site, in_chat]
uses: []
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Cross-references

`labyrinthe::books::content::cross_references`

| | |
| --- | --- |
| Status | Existing · changes planned in Rules in chat |
| Parent | [`labyrinthe::books::content`](../README.md) |
| Sub-features | [`labyrinthe::books::content::cross_references::in_print`](in_print.md)<br>[`labyrinthe::books::content::cross_references::on_the_site`](on_the_site.md)<br>[`labyrinthe::books::content::cross_references::in_chat`](in_chat.md) |

## Overview

Wherever the rules say "see Stackable Glyphs", the reader can follow it, within a book or across books. How a reference is followed depends on the medium: a page number in print, a link on the web site.

## User stories

- As a reader, I want "see Stackable Glyphs" to take me to it, so that I can follow the rules across sections and books.

## Business rules

1. Every heading, spell and ability can be pointed at by its name.
2. A reference to something that doesn't exist is an error, so that a renamed section can't leave dead pointers.
3. A reference reads as the writer wrote it; the medium adds how to follow it.
4. A reference to a book not converted yet reads as plain text until that book arrives.
5. *Planned in Rules in chat:* A chat assistant can follow references too, and ask what refers to a rule.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::content::entries::powers`](../entries/powers.md): Powers
- [`labyrinthe::books::content::entries::post_8th_abilities`](../entries/post_8th_abilities.md): Post-8th abilities
- [`labyrinthe::books::content::entries::guilds`](../entries/guilds.md): Guilds, churches and factions
- [`labyrinthe::books::content::writing`](../writing.md): Plain-text writing
- [`labyrinthe::books::content::shared_content`](../shared_content.md): Shared content
- [`labyrinthe::books::presentation::entry_layouts`](../../presentation/entry_layouts.md): Entry layouts
- [`labyrinthe::books::review::checks`](../../review/checks.md): Automatic checks
- [`labyrinthe::books::suggestions::before_sending`](../../suggestions/before_sending.md): Checks before sending (planned: Suggestions)
