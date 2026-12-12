---
fqn: labyrinthe::books::suggestions::accounts
title: Contributor accounts
status: planned
milestone: suggestions
order: [sign_in, contribution_terms, credit, privacy, suspension]
uses: []
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Contributor accounts

`labyrinthe::books::suggestions::accounts`

| | |
| --- | --- |
| Status | Planned · Suggestions |
| Parent | [`labyrinthe::books::suggestions`](../README.md) |
| Sub-features | [`labyrinthe::books::suggestions::accounts::sign_in`](sign_in.md)<br>[`labyrinthe::books::suggestions::accounts::contribution_terms`](contribution_terms.md)<br>[`labyrinthe::books::suggestions::accounts::credit`](credit.md)<br>[`labyrinthe::books::suggestions::accounts::privacy`](privacy.md)<br>[`labyrinthe::books::suggestions::accounts::suspension`](suspension.md) |

## Overview

Suggesting needs an account, so that the committee knows who suggested what and can credit them. Reading never does.

## User stories

- As a contributor, I want to sign in with an account I already have, so that I don't need another password.

## Business rules

1. An account is needed to suggest a change or report a problem, and for nothing else.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::suggestions::in_chat`](../in_chat.md): Suggesting in chat (planned: Suggestions)
- [`labyrinthe::books::suggestions::on_the_site`](../on_the_site.md): Suggesting on the site (planned: Suggestions)
- [`labyrinthe::books::suggestions::in_word`](../in_word/README.md): Suggesting in Word (planned: Suggesting in Word)
- [`labyrinthe::books::suggestions::in_word::uploading`](../in_word/uploading.md): Uploading changes (planned: Suggesting in Word)
- [`labyrinthe::books::suggestions::reporting_problems`](../reporting_problems.md): Reporting a problem (planned: Suggestions)
- [`labyrinthe::books::suggestions::limits`](../limits.md): Limits (planned: Suggestions)
