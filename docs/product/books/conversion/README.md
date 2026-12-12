---
fqn: labyrinthe::books::conversion
title: Rulebook conversion
status: existing
order: [new_book, transcription, proofreading]
uses: []
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Rulebook conversion

`labyrinthe::books::conversion`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books`](../README.md) |
| Sub-features | [`labyrinthe::books::conversion::new_book`](new_book.md)<br>[`labyrinthe::books::conversion::transcription`](transcription.md)<br>[`labyrinthe::books::conversion::proofreading`](proofreading.md) |

## Overview

Bringing an existing Labyrinthe rulebook into the project, a section at a time, faithful to the original.

## User stories

- As a member of the rules committee, I want each rulebook transcribed faithfully and in reviewable pieces, so that the conversion can be checked against the original.

## Business rules

1. The original rulebooks are © The Labyrinthe Club Ltd. and never published by the project.
2. A conversion transcribes; any change to the rules it reveals is proposed separately.
3. Each book's conversion is tracked as one piece of work, its sections ticked off as they are done.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
