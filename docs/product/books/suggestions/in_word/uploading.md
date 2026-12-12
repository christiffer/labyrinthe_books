---
fqn: labyrinthe::books::suggestions::in_word::uploading
title: Uploading changes
status: planned
milestone: word
uses:
  - labyrinthe::books::suggestions::accounts
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Uploading changes

`labyrinthe::books::suggestions::in_word::uploading`

| | |
| --- | --- |
| Status | Planned · Suggesting in Word |
| Parent | [`labyrinthe::books::suggestions::in_word`](README.md) |

## Overview

A signed-in contributor uploads their edited document. Its tracked changes become one suggestion; a large one is split, a suggestion per chapter.

## User stories

- As a contributor, I want to upload my document once, so that all my changes are sent together.

## Business rules

1. Uploading needs an account.
2. Only a document downloaded from the site can be uploaded.
3. A document's changes become one suggestion, or one per chapter when they span many chapters.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::suggestions::accounts`](../accounts/README.md): Contributor accounts (planned: Suggestions)

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
