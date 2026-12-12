---
fqn: labyrinthe::books::suggestions::in_word::import_report
title: Upload report
status: planned
milestone: word
uses:
  - labyrinthe::books::suggestions::before_sending
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Upload report

`labyrinthe::books::suggestions::in_word::import_report`

| | |
| --- | --- |
| Status | Planned · Suggesting in Word |
| Parent | [`labyrinthe::books::suggestions::in_word`](README.md) |

## Overview

After an upload, the contributor sees what became of each change: sent, refused and why, or needing their attention. Nothing is sent until they agree.

## User stories

- As a contributor, I want a list of what will be sent and what was refused, so that I can fix and upload again.

## Business rules

1. The report lists every tracked change and comment found.
2. Refusals and warnings are explained in plain words, as for any suggestion.
3. Nothing is sent until the contributor has seen the report and agreed.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::suggestions::before_sending`](../before_sending.md): Checks before sending (planned: Suggestions)

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
