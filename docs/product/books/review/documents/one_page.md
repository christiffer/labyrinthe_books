---
fqn: labyrinthe::books::review::documents::one_page
title: One-page summary
status: planned
milestone: draft_rules
uses:
  - labyrinthe::books::review::highlighted_changes
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# One-page summary

`labyrinthe::books::review::documents::one_page`

| | |
| --- | --- |
| Status | Planned · Draft rules and review documents |
| Parent | [`labyrinthe::books::review::documents`](README.md) |

## Overview

Each request or draft rule under review has a short document of its own, normally one page, that shows the change in its book's own look, with what a reviewer needs beside it.

## User stories

- As a member of the rules committee, I want one page per change, so that I can send or print just the one we are discussing.

## Business rules

1. A suggested change's page shows its passage with the change marked as in highlighted changes, its book and place, who suggested it by their chosen name, the warnings it was sent with, and its link.
2. A problem report's page shows the passages it is about and the report.
3. A draft rule's page shows it as it would print in its book, with its kind of change, its place, its status and its revision; an amendment shows the passage it changes with the change marked.
4. The page is made again whenever its request or draft changes.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::review::highlighted_changes`](../highlighted_changes.md): Highlighted changes

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::review::documents::collated`](collated.md): Collated draft (planned: Draft rules and review documents)
