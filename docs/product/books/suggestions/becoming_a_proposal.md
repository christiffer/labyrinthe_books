---
fqn: labyrinthe::books::suggestions::becoming_a_proposal
title: Becoming a proposal
status: planned
milestone: suggestions
uses:
  - labyrinthe::books::review::preview
  - labyrinthe::books::review::checks
  - labyrinthe::books::suggestions::accounts::credit
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Becoming a proposal

`labyrinthe::books::suggestions::becoming_a_proposal`

| | |
| --- | --- |
| Status | Planned · Suggestions |
| Parent | [`labyrinthe::books::suggestions`](README.md) |

## Overview

A sent suggestion becomes a proposal like any other, credited to the contributor, with its preview and checks. The contributor is given its link and can follow it in public; the committee may reword it, combine it with others or decline it.

## User stories

- As a contributor, I want a link to my suggestion, so that I can see what becomes of it.
- As a member of the rules committee, I want to tidy a suggestion up before accepting it, so that a good idea isn't lost to its wording.

## Business rules

1. Each suggestion becomes one proposal, credited to the contributor's chosen name.
2. A suggestion is based on the text as the contributor read it; if the books have changed since, the committee reconciles the two.
3. The rules committee may change a suggestion before accepting it, or decline it with a reason.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::review::preview`](../review/preview.md): Preview
- [`labyrinthe::books::review::checks`](../review/checks.md): Automatic checks
- [`labyrinthe::books::suggestions::accounts::credit`](accounts/credit.md): Credit (planned: Suggestions)

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::suggestions::in_word`](in_word/README.md): Suggesting in Word (planned: Suggesting in Word)
- [`labyrinthe::books::suggestions::in_word::comments`](in_word/comments.md): Comments (planned: Suggesting in Word)
