# PDF build

`labyrinthe::books::build::pdf`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::build`](README.md) |

## Overview

`devbox run build [book]`: each book as `build/<book>.pdf`.

## User stories

- As a player, I want a printable book, so that I can read it offline and at the table.

## Business rules

None beyond its parent's.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::build::toolchain`](toolchain/README.md): Toolchain

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::build::changes_pdf`](changes_pdf.md): Changes PDF
- [`labyrinthe::books::ci::check`](../ci/check.md): Check
