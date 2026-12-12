# New book

`labyrinthe::books::conversion::new_book`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::conversion`](README.md) |

## Overview

`devbox run new-book <book> "<Title>" "<Folder>/<File>.pdf"`: the book's folder, `book.yaml`, `main.typ`, an empty introduction, the cover cut from the source's first page (`scripts/authoring.sh` for ImageMagick and Ghostscript) and its line in `books/_order.yaml`. `scripts/typeset-cover.sh` renders a typeset cover for a source with no usable one.

## User stories

- As a maintainer, I want a new book scaffolded in one command, so that conversion starts from a book that already builds.

## Business rules

1. The new book is added at the end of `books/_order.yaml`.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::books`](../content/books.md): Book definition
- [`labyrinthe::books::build::cover`](../build/cover.md): Cover
- [`labyrinthe::books::build::toolchain`](../build/toolchain.md): Toolchain

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
