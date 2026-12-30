---
fqn: labyrinthe::books::content::entries::classes
title: Classes
status: existing
uses:
  - labyrinthe::books::content::shared_content
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Classes

`labyrinthe::books::content::entries::classes`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::content::entries`](README.md) |

## Overview

A class is kept as one entry: its background, its description and restrictions, what it gains at each level, and how it develops after 6th and 8th level. Characters start at 8th level, so a standard class can also be shown as the finished 8th-level character: its own book prints that, and the table of levels goes to the multi-classing rulebook, for characters who take the class as a second one. The life scales of the other races are divided in the same way. A class that comes in versions prints each version in turn, under its own heading with its own table of levels.

## User stories

- As a player, I want a class's levels, life and abilities set out the same way in every book, so that I can compare classes at a glance.
- As a member of the rules committee, I want a class's background kept apart from its rules, so that a book about the setting can print the background without the rules.
- As a member of the rules committee, I want a class's post-6th abilities kept with their cost, table and limit, so that a change to one is a change to a value, not to a sentence.
- As a new player, I want a class's page to show the 8th-level character I start with, so that I don't have to add up eight levels to find it.
- As a player multi-classing into a standard class, I want its level-by-level tables beside the multi-class rules and costs, so that I can see what each level gives me.

## Business rules

1. A class gives its progression in one way only: a table of levels, a set of versions each with its own levels, or its own tables where the source's columns don't fit a table of levels. A class may have none, if it is only restrictions.
2. Where a class has a table of levels, life at each level is kept with the level it belongs to.
3. A post-6th ability has a cost, the table it counts as and how many times it can be bought, each kept as a value.
4. Post-8th development is written as text, followed by the class's own post-8th tables where it has them.
5. The background is setting, not rules, and is printed before the description.
6. A class shown as an 8th-level character gives its totals at 8th level: life, armour, power, uses per day (rounded down), and the skill level of each skill that has one.
7. Its table of levels is then printed in the multi-classing rulebook instead, and each of the two places points to the other. Ability descriptions and armour rules stay with the class.
8. The 8th-level character can't disagree with the table of levels on life, dexterity armour class, power or skill levels: a change to one that isn't made to the other can't be accepted.
9. A specialist book's life scale appendix gives each race and class's life at 8th level only, with the races' variations. The scales for every level are printed once, in the multi-classing rulebook, and the two places point to each other.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::shared_content`](../shared_content.md): Shared content

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
