# Proof

`labyrinthe::books::conversion::proof`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::conversion`](README.md) |

## Overview

`devbox run proof <book> first-last`: builds the book and prints the words that differ from those source pages.

## User stories

- As a maintainer, I want a transcription checked word by word against its source, so that typos don't slip in.

## Business rules

1. Differences in punctuation and layout are ignored.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::build::pdf`](../build/pdf.md): PDF build
- [`labyrinthe::books::conversion::source_text`](source_text.md): Source text

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
