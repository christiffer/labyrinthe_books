---
fqn: labyrinthe::books::site
title: Web site
status: existing
planned_changes: [rules_in_chat]
order: [navigation, search, speed]
uses:
  - labyrinthe::books::content::catalogue
  - labyrinthe::books::presentation::entry_layouts
  - labyrinthe::books::content::writing
  - labyrinthe::books::content::cross_references::on_the_site
  - labyrinthe::books::print
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Web site

`labyrinthe::books::site`

| | |
| --- | --- |
| Status | Existing · changes planned in Rules in chat |
| Parent | [`labyrinthe::books`](../README.md) |
| Sub-features | [`labyrinthe::books::site::navigation`](navigation.md)<br>[`labyrinthe::books::site::search`](search.md)<br>[`labyrinthe::books::site::speed`](speed.md) |

## Overview

Every book online, readable on a phone, updated with each release.

## User stories

- As a player, I want to read the rules on my phone, so that I don't need a PDF.

## Business rules

1. The site shows the same rules as the printed books of the same release.
2. A new book appears on the site with no extra work.
3. *Planned in Rules in chat:* The site explains how to connect a chat assistant to the rules.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::catalogue`](../content/catalogue/README.md): Book catalogue
- [`labyrinthe::books::presentation::entry_layouts`](../presentation/entry_layouts.md): Entry layouts
- [`labyrinthe::books::content::writing`](../content/writing.md): Plain-text writing
- [`labyrinthe::books::content::cross_references::on_the_site`](../content/cross_references/on_the_site.md): References on the site
- [`labyrinthe::books::print`](../print/README.md): Printed books

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::chat::connecting`](../chat/connecting.md): Connecting an assistant (planned: Rules in chat)
- [`labyrinthe::books::chat::reading`](../chat/reading.md): Reading an entry (planned: Rules in chat)
- [`labyrinthe::books::chat::citations`](../chat/citations.md): Citations (planned: Rules in chat)
- [`labyrinthe::books::review::checks`](../review/checks.md): Automatic checks
- [`labyrinthe::books::releases`](../releases/README.md): Releases
