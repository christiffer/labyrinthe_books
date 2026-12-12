# Toolchain

`labyrinthe::books::build::toolchain`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::build`](README.md) |

## Overview

The pinned tools in `devbox.json`: Typst, fonts, yamlfmt, typstyle, check-jsonschema, Pagefind and the rest. ImageMagick and Ghostscript, which only authoring needs, are a Devbox project of their own (`scripts/authoring/`) so that CI doesn't install them.

## User stories

- As a member of the rules committee, I want everyone's builds to match CI's, so that a PDF built locally is the PDF that will be released.

## Business rules

1. Always build through Devbox, never with system tools, so that system fonts and versions can't leak into a PDF.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::build::pdf`](pdf.md): PDF build
- [`labyrinthe::books::site::pages`](../site/pages.md): Site pages
- [`labyrinthe::books::site::search`](../site/search.md): Site search
- [`labyrinthe::books::site::page_weight`](../site/page_weight.md): Page weight
- [`labyrinthe::books::ci::pre_commit`](../ci/pre_commit.md): Pre-commit hooks
- [`labyrinthe::books::conversion::new_book`](../conversion/new_book.md): New book
- [`labyrinthe::books::conversion::source_text`](../conversion/source_text.md): Source text
