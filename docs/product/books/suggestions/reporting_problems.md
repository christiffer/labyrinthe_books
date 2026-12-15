---
fqn: labyrinthe::books::suggestions::reporting_problems
title: Reporting a problem
status: planned
milestone: suggestions
uses:
  - labyrinthe::books::suggestions::accounts
  - labyrinthe::books::suggestions::filing
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Reporting a problem

`labyrinthe::books::suggestions::reporting_problems`

| | |
| --- | --- |
| Status | Planned · Suggestions |
| Parent | [`labyrinthe::books::suggestions`](README.md) |

## Overview

A contributor who can't or doesn't want to write the fix describes the problem instead, from chat or the site. It is filed for the rules committee with the passage it is about, like a suggestion.

## User stories

- As a player, I want to report a rule that seems wrong without proposing new wording, so that the committee can decide how to fix it.

## Business rules

1. A report names the book and passage it is about, or, for something missing or two books that disagree, the passages that come closest.
2. A report changes nothing in the books.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::suggestions::accounts`](accounts/README.md): Contributor accounts (planned: Suggestions)
- [`labyrinthe::books::suggestions::filing`](filing.md): Filing for the committee (planned: Suggestions)

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::suggestions::on_the_site`](on_the_site.md): Suggesting on the site (planned: Suggestions)
