---
fqn: labyrinthe::books::suggestions::in_word::tracked_changes
title: Tracked changes
status: planned
milestone: word
uses:
  - labyrinthe::books::suggestions::what_can_be_changed
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Tracked changes

`labyrinthe::books::suggestions::in_word::tracked_changes`

| | |
| --- | --- |
| Status | Planned · Suggesting in Word |
| Parent | [`labyrinthe::books::suggestions::in_word`](README.md) |

## Overview

Only tracked changes to editable text are taken from the document: insertions, deletions, and bold and italics.

## User stories

- As a contributor, I want to know which of my changes were taken, so that none is lost without my knowing.

## Business rules

1. Changes made with Track Changes off are refused, passage by passage, and the contributor is told which.
2. Formatting other than bold and italics is ignored.
3. A change to locked text can't be made.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::suggestions::what_can_be_changed`](../what_can_be_changed.md): What can be changed (planned: Suggestions)

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
