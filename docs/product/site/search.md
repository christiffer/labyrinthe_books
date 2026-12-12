---
fqn: labyrinthe::books::site::search
title: Search
status: existing
uses:
  - labyrinthe::books::site::navigation
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Search

`labyrinthe::books::site::search`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::site`](README.md) |

## Overview

Full-text search across every book at once.

## User stories

- As a reader, I want to search every book at once, so that I find a rule without knowing which book it is in.

## Business rules

None beyond its parent's.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::site::navigation`](navigation.md): Navigation

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
