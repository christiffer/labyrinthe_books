---
fqn: labyrinthe::books::suggestions::before_sending
title: Checks before sending
status: planned
milestone: suggestions
uses:
  - labyrinthe::books::content::validation
  - labyrinthe::books::content::cross_references
  - labyrinthe::books::content::glossary
  - labyrinthe::books::content::shared_content
  - labyrinthe::books::review::checks
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Checks before sending

`labyrinthe::books::suggestions::before_sending`

| | |
| --- | --- |
| Status | Planned · Suggestions |
| Parent | [`labyrinthe::books::suggestions`](README.md) |

## Overview

Before a suggestion is sent, the committee's checks that can run at once are run on it, and anything wrong is explained in plain words, so that a contributor can put it right themselves. The rest run when the committee takes it up.

## User stories

- As a contributor, I want to know straight away if my change breaks something, so that I can fix it before sending.
- As a member of the rules committee, I want suggestions to pass the quick checks before they reach me, so that I review rules, not mistakes.

## Business rules

1. A suggestion that fails the checks isn't sent, and the contributor is told why in plain words.
2. Changing a term the glossary says is right is pointed out to the contributor, not refused.
3. Renaming a section heading that other text points to says which text points to it.
4. Changing text that several books print says which books will change.
5. What is pointed out goes with the suggestion to the committee. Unlike a failed check, it doesn't stop the suggestion.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::validation`](../content/validation.md): Content validation
- [`labyrinthe::books::content::cross_references`](../content/cross_references/README.md): Cross-references
- [`labyrinthe::books::content::glossary`](../content/glossary.md): Glossary
- [`labyrinthe::books::content::shared_content`](../content/shared_content.md): Shared content
- [`labyrinthe::books::review::checks`](../review/checks.md): Automatic checks

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::suggestions::in_chat`](in_chat.md): Suggesting in chat (planned: Suggestions)
- [`labyrinthe::books::suggestions::on_the_site`](on_the_site.md): Suggesting on the site (planned: Suggestions)
- [`labyrinthe::books::suggestions::filing`](filing.md): Filing for the committee (planned: Suggestions)
