---
fqn: labyrinthe::books::content::shared_content
title: Shared content
status: existing
uses:
  - labyrinthe::books::content::cross_references
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Shared content

`labyrinthe::books::content::shared_content`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::content`](README.md) |

## Overview

When two books print the same text, it is written once, belongs to one book, and the other books include it.

## User stories

- As a member of the rules committee, I want shared text changed in one place, so that the books can't drift apart.

## Business rules

1. A change to shared text changes every book that prints it, and is reviewed as a change to each.
2. Before text is shared, the books agree on one wording; that is a rules change in its own right.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::cross_references`](cross_references/README.md): Cross-references

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::content::entries::classes`](entries/classes.md): Classes
- [`labyrinthe::books::content::entries::races`](entries/races.md): Races
- [`labyrinthe::books::content::entries::powers`](entries/powers.md): Powers
- [`labyrinthe::books::content::entries::post_8th_abilities`](entries/post_8th_abilities.md): Post-8th abilities
- [`labyrinthe::books::content::entries::guilds`](entries/guilds.md): Guilds, churches and factions
- [`labyrinthe::books::content::writing`](writing.md): Plain-text writing
- [`labyrinthe::books::chat::reading`](../chat/reading.md): Reading an entry (planned: Rules in chat)
- [`labyrinthe::books::review::highlighted_changes`](../review/highlighted_changes.md): Highlighted changes
- [`labyrinthe::books::review::documents::collated`](../review/documents/collated.md): Collated draft (planned: Draft rules and review documents)
- [`labyrinthe::books::suggestions::before_sending`](../suggestions/before_sending.md): Checks before sending (planned: Suggestions)
- [`labyrinthe::books::suggestions::filing`](../suggestions/filing.md): Filing for the committee (planned: Suggestions)
- [`labyrinthe::books::releases::release_notes`](../releases/release_notes.md): Release notes
