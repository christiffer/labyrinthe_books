---
fqn: labyrinthe::books::suggestions::on_the_site
title: Suggesting on the site
status: planned
milestone: suggestions
uses:
  - labyrinthe::books::site
  - labyrinthe::books::suggestions::accounts
  - labyrinthe::books::suggestions::filing
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Suggesting on the site

`labyrinthe::books::suggestions::on_the_site`

| | |
| --- | --- |
| Status | Planned · Suggestions |
| Parent | [`labyrinthe::books::suggestions`](README.md) |

## Overview

Each entry and text section on the site has a "Suggest an edit" link. It opens the passage in a simple editor beside a preview of how it will look.

## User stories

- As a contributor reading the site, I want to fix a typo where I see it, so that it takes a minute.

## Business rules

1. The editor offers only what a suggestion can change: words, bold and italics.
2. The preview shows the passage as the books will print it.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::site`](../site/README.md): Web site
- [`labyrinthe::books::suggestions::accounts`](accounts/README.md): Contributor accounts (planned: Suggestions)
- [`labyrinthe::books::suggestions::filing`](filing.md): Filing for the committee (planned: Suggestions)

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
