---
fqn: labyrinthe::books::suggestions::accounts::credit
title: Credit
status: planned
milestone: suggestions
uses: []
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Credit

`labyrinthe::books::suggestions::accounts::credit`

| | |
| --- | --- |
| Status | Planned · Suggestions |
| Parent | [`labyrinthe::books::suggestions::accounts`](README.md) |

## Overview

A contributor chooses the name they are credited by. It appears on their suggestions and reports, and in the release notes.

## User stories

- As a contributor, I want to be credited by the name I choose, so that my email address stays private.

## Business rules

1. Contributors are credited only by the name they chose.
2. A contributor can change that name; it is used for what they send from then on, and what was already sent keeps the name it was sent under.
3. No two contributors have the same name, and the rules committee can refuse a name that impersonates someone or gives offence.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::suggestions::filing`](../filing.md): Filing for the committee (planned: Suggestions)
- [`labyrinthe::books::releases::release_notes`](../../releases/release_notes.md): Release notes
