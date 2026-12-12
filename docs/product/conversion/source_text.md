# Source text

`labyrinthe::books::conversion::source_text`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::conversion`](README.md) |

## Overview

`devbox run source <book> [first-last]`: the source PDF's pages as compact text, or a map of its pages; `--image` renders a page.

## User stories

- As a maintainer, I want the source as text, so that I transcribe it without opening the PDF.

## Business rules

None beyond its parent's.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::books`](../content/books.md): Book definition
- [`labyrinthe::books::build::toolchain`](../build/toolchain.md): Toolchain

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::conversion::proof`](proof.md): Proof
