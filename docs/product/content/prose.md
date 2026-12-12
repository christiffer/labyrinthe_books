# Markdown prose

`labyrinthe::books::content::prose`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::content`](README.md) |

## Overview

`prose()` (`books/lib/markdown.typ`, cmarker) renders the Markdown in `text/*.md` and in data files' prose fields, with smart quotes and raw Typst off. A `<glyph font="…">` tag types a glyph in a book font (a rune), and `<!-- include: … -->` lines pull in shared content.

## User stories

- As a contributor, I want to write rules text as Markdown, so that I don't need to know Typst.

## Business rules

1. Raw Typst is off in Markdown: formatting comes from the shared lib.
2. cmarker is imported only through `books/lib/markdown.typ`, which pins its version.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::shared_content`](shared_content.md): Shared content
- [`labyrinthe::books::content::references`](references.md): References

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::layout::components`](../layout/components.md): Components
- [`labyrinthe::books::build::pdf`](../build/pdf.md): PDF build
- [`labyrinthe::books::site::pages`](../site/pages.md): Site pages
