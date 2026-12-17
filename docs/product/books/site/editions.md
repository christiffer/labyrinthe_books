---
fqn: labyrinthe::books::site::editions
title: Earlier editions
status: planned
milestone: one_site
uses:
  - labyrinthe::books::releases
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Earlier editions

`labyrinthe::books::site::editions`

| | |
| --- | --- |
| Status | Planned · One site |
| Parent | [`labyrinthe::books::site`](README.md) |

## Overview

Each release's site stays online at an address of its own, beside the current one, so that a link to a passage keeps showing what it showed when it was shared, and a game run on an earlier edition can still read it.

## User stories

- As a player, I want to read the edition my event runs on, so that I play by the rules the organisers chose.
- As a reader, I want a link someone shared to show the passage they meant, so that a discussion still makes sense after a new release.
- As a contributor, I want a suggestion from an earlier edition matched to the passage I read, so that it reaches the right place in the current rules.

## Business rules

1. The site's main address always shows the latest full release.
2. Every full release's site stays readable at an address that names its edition, for as long as the site is served.
3. A page of an earlier edition says which edition it is and links to the same passage in the latest one, when it is still there.
4. Search on an earlier edition searches that edition.
5. "Suggest an edit" on an earlier edition opens the passage as the latest release prints it, matched by the edition the reader was on.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::releases`](../releases/README.md): Releases

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
