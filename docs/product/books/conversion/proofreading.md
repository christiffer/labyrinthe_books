---
fqn: labyrinthe::books::conversion::proofreading
title: Proofreading
status: existing
uses:
  - labyrinthe::books::print
  - labyrinthe::books::conversion::transcription
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Proofreading

`labyrinthe::books::conversion::proofreading`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::conversion`](README.md) |

## Overview

A converted section is compared word by word with the original's pages, listing every difference.

## User stories

- As a contributor, I want a transcription checked against its original, so that typos don't slip in.

## Business rules

1. Differences in punctuation and layout aren't reported, only in words.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::print`](../print/README.md): Printed books
- [`labyrinthe::books::conversion::transcription`](transcription.md): Transcription

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
