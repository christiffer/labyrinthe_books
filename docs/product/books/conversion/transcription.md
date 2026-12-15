---
fqn: labyrinthe::books::conversion::transcription
title: Transcription
status: existing
uses:
  - labyrinthe::books::content::catalogue
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Transcription

`labyrinthe::books::conversion::transcription`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::conversion`](README.md) |

## Overview

The original's pages are made available as text to transcribe from, with a map of its pages and a picture of a page when a table's layout matters.

## User stories

- As a contributor, I want the original's words to copy from, so that I transcribe rather than retype.

## Business rules

None beyond its parent's.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::catalogue`](../content/catalogue/README.md): Book catalogue

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::conversion::proofreading`](proofreading.md): Proofreading
