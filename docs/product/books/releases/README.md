---
fqn: labyrinthe::books::releases
title: Releases
status: existing
planned_changes: [rules_in_chat]
order: [release_notes]
uses:
  - labyrinthe::books::print
  - labyrinthe::books::site
  - labyrinthe::books::review::highlighted_changes
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Releases

`labyrinthe::books::releases`

| | |
| --- | --- |
| Status | Existing · changes planned in Rules in chat |
| Parent | [`labyrinthe::books`](../README.md) |
| Sub-features | [`labyrinthe::books::releases::release_notes`](release_notes.md) |

## Overview

Numbered editions of the rules: every book and the site, published together, each book with its changes since the previous edition.

## User stories

- As a player, I want numbered releases, so that everyone plays by the same rules.

## Business rules

1. Editions are numbered by year and month, then by the release within the month.
2. Every book and the site are released together, under one edition number.
3. A trial release is published for review but not put on the web site.
4. *Planned in Rules in chat:* A release, other than a trial release, also updates the rules chat assistants answer from. Changes accepted since the last release reach chat only with the next release.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::print`](../print/README.md): Printed books
- [`labyrinthe::books::site`](../site/README.md): Web site
- [`labyrinthe::books::review::highlighted_changes`](../review/highlighted_changes.md): Highlighted changes

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::site::editions`](../site/editions.md): Earlier editions (planned: One site)
- [`labyrinthe::books::chat::editions`](../chat/editions.md): Released rules (planned: Rules in chat)
- [`labyrinthe::books::chat::freshness`](../chat/freshness.md): Up to date (planned: Rules in chat)
- [`labyrinthe::books::draft_rules::integration`](../draft_rules/integration.md): Integrating an approved rule (planned: Draft rules and review documents)
