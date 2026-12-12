---
fqn: labyrinthe::books::suggestions::in_word
title: Suggesting in Word
status: planned
milestone: word
order: [download, uploading, tracked_changes, comments, import_report]
uses:
  - labyrinthe::books::suggestions::accounts
  - labyrinthe::books::suggestions::becoming_a_proposal
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Suggesting in Word

`labyrinthe::books::suggestions::in_word`

| | |
| --- | --- |
| Status | Planned · Suggesting in Word |
| Parent | [`labyrinthe::books::suggestions`](../README.md) |
| Sub-features | [`labyrinthe::books::suggestions::in_word::download`](download.md)<br>[`labyrinthe::books::suggestions::in_word::uploading`](uploading.md)<br>[`labyrinthe::books::suggestions::in_word::tracked_changes`](tracked_changes.md)<br>[`labyrinthe::books::suggestions::in_word::comments`](comments.md)<br>[`labyrinthe::books::suggestions::in_word::import_report`](import_report.md) |

## Overview

For contributors who prefer to work in a word processor: they download a book as a Word document, edit it with Track Changes on, and upload it. The tracked changes become a suggestion like one made in chat or on the site.

## User stories

- As a contributor used to Word, I want to suggest changes in Word with Track Changes, so that I work the way I already do.
- As a member of the rules committee, I want changes made in Word to arrive as ordinary suggestions, so that I review them like any other.

## Business rules

1. A Word document is only a way to make a suggestion: the books are never edited through it directly.
2. What can be changed, the checks before sending and the limits are the same as for any suggestion.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::suggestions::accounts`](../accounts/README.md): Contributor accounts (planned: Suggestions)
- [`labyrinthe::books::suggestions::becoming_a_proposal`](../becoming_a_proposal.md): Becoming a proposal (planned: Suggestions)

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
