---
fqn: labyrinthe::books::content::writing
title: Plain-text writing
status: existing
uses:
  - labyrinthe::books::content::cross_references
  - labyrinthe::books::content::shared_content
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Plain-text writing

`labyrinthe::books::content::writing`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::content`](README.md) |

## Overview

Rules text is written in a simple plain-text form with light marks for emphasis, lists and headings, including the runes some books print.

## User stories

- As a contributor, I want to write rules as ordinary text, so that I don't need to learn typesetting to contribute.

## Business rules

1. Writers can't change the look from the text; the house style decides it.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::cross_references`](cross_references/README.md): Cross-references
- [`labyrinthe::books::content::shared_content`](shared_content.md): Shared content

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::content::entries`](entries/README.md): Structured entries
- [`labyrinthe::books::presentation::entry_layouts`](../presentation/entry_layouts.md): Entry layouts
- [`labyrinthe::books::print`](../print/README.md): Printed books
- [`labyrinthe::books::site`](../site/README.md): Web site
- [`labyrinthe::books::suggestions::what_can_be_changed`](../suggestions/what_can_be_changed.md): What can be changed (planned: Suggestions)
- [`labyrinthe::books::draft_rules::drafting`](../draft_rules/drafting.md): Drafting a rule (planned: Draft rules and review documents)
