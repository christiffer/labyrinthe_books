# Render

`labyrinthe::books::word::export::render`

| | |
| --- | --- |
| Status | Planned · Word round trip |
| Parent | [`labyrinthe::books::word::export`](README.md) |

## Overview

The chapter's site HTML converted to `.docx` with pandoc and a reference document whose styles follow the theme (headings, tables, red labels).

## User stories

- As a contributor, I want headings and tables in the document, so that I can find my way around.

## Business rules

1. Built from the site's HTML at a `main` commit, so it shows the text as the books render it, includes resolved.
2. Exported per chapter or per book (all chapters, one document).

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::site::pages`](../../site/pages/README.md): Site pages
- [`labyrinthe::books::build::toolchain::image`](../../build/toolchain/image.md): Toolchain image

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::word::export::download`](download.md): Download
