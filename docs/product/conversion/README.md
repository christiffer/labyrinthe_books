# Rulebook conversion

`labyrinthe::books::conversion`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books`](../README.md) |
| Sub-features | [`labyrinthe::books::conversion::new_book`](new_book.md)<br>[`labyrinthe::books::conversion::source_text`](source_text.md)<br>[`labyrinthe::books::conversion::proof`](proof.md) |

## Overview

Turning a source rulebook PDF (outside the repository) into a book, a chunk at a time, tracked on the book's `new book` issue, following the `convert-book` skill (`.claude/skills/convert-book/`).

## User stories

- As a maintainer, I want each rulebook transcribed faithfully and in reviewable pieces, so that the conversion can be checked against the source.

## Business rules

1. Source rulebooks are © The Labyrinthe Club Ltd. and never committed; `book.yaml`'s `source` names one relative to `$LABY_SOURCES`.
2. One branch (`book/<book>`) and draft PR per book.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
