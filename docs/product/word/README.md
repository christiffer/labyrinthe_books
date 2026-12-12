# Word round trip

`labyrinthe::books::word`

| | |
| --- | --- |
| Status | Planned · Word round trip |
| Parent | [`labyrinthe::books`](../README.md) |
| Sub-features | [`labyrinthe::books::word::export`](export/README.md)<br>[`labyrinthe::books::word::import`](import/README.md) |

## Overview

Download a book or chapter as a Word document, edit it with Track Changes, upload it, and the tracked changes become a proposal. For contributors who work best in Word.

## User stories

- As a club member who writes in Word, I want to review a whole chapter in Word with tracked changes, so that I can work the way I always have.

## Business rules

1. Only tracked changes inside editable text are applied; everything else is reported, never guessed.
2. An import becomes an ordinary proposal: the same validation, PR and status as any channel.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::gateway::proposals`](../gateway/proposals/README.md): Proposals

## Depends on

Features that must be delivered before it can be.

- [`labyrinthe::books::gateway::proposals`](../gateway/proposals/README.md): Proposals
- [`labyrinthe::books::site::pages::unit_markers`](../site/pages/unit_markers.md): Unit markers

## Used by

Features that use or depend on this one.

None.
