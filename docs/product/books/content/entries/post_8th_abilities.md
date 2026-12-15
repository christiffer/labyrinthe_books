---
fqn: labyrinthe::books::content::entries::post_8th_abilities
title: Post-8th abilities
status: existing
uses:
  - labyrinthe::books::content::shared_content
  - labyrinthe::books::content::cross_references
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Post-8th abilities

`labyrinthe::books::content::entries::post_8th_abilities`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::content::entries`](README.md) |

## Overview

Abilities bought after 8th level are kept the same way in every book: the name written on the character card, who can buy it, its cost and a description. They make up the post-8th tables of races and books. A class's own post-8th tables (such as the Neuronics Trees) are tables of their own, not lists of post-8th abilities.

## User stories

- As a player, I want an ability's card name, who can buy it and its cost in one row, so that I can copy it onto my character card.
- As a player, I want to find a post-8th ability in the index under the name I know it by, so that I don't need to know which table it is in.
- As a member of the rules committee, I want one model for post-8th abilities across all the books, so that the tables can be compared and checked.

## Business rules

1. An ability's title is the name on the character card.
2. Who can buy it and what it costs are kept as values. Where the cost differs by class, each class gets its own row beside the one description.
3. An ability the source gives only a name for has no description.
4. Every ability is in the index and can be referred to, under its title or under another term chosen for it.
5. A table may print another book's ability whole, by including it.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::shared_content`](../shared_content.md): Shared content
- [`labyrinthe::books::content::cross_references`](../cross_references/README.md): Cross-references

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::content::entries::races`](races.md): Races
