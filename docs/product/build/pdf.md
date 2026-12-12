# PDF build

`labyrinthe::books::build::pdf`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::build`](README.md) |

## Overview

`devbox run build [book]`: each book as `build/<book>.pdf`, in the order of `books/_order.yaml`, with a table of contents and a page break between chapters. `devbox run watch <book>` rebuilds on change.

## User stories

- As a player, I want a printable book, so that I can read it offline and at the table.

## Business rules

1. `VERSION` and `DATE` set the edition printed on the cover; otherwise `git describe` and the current month.
2. With `STRICT=1`, a warning fails the build.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::build::toolchain`](toolchain.md): Toolchain
- [`labyrinthe::books::content::books`](../content/books.md): Book definition
- [`labyrinthe::books::layout::components`](../layout/components.md): Components
- [`labyrinthe::books::content::prose`](../content/prose.md): Markdown prose
- [`labyrinthe::books::content::references`](../content/references.md): References
- [`labyrinthe::books::build::cover`](cover.md): Cover
- [`labyrinthe::books::build::book_index`](book_index.md): Book index

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::build::changes_pdf`](changes_pdf.md): Changes PDF
- [`labyrinthe::books::site::pages`](../site/pages.md): Site pages
- [`labyrinthe::books::ci::check`](../ci/check.md): Check
- [`labyrinthe::books::ci::compare`](../ci/compare.md): Compare
- [`labyrinthe::books::ci::release`](../ci/release.md): Release
- [`labyrinthe::books::conversion::proof`](../conversion/proof.md): Proof
