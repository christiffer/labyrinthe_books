# Toolchain

`labyrinthe::books::build::toolchain`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::build`](README.md) |

## Overview

The pinned tools in `devbox.json`: Typst, fonts, yamlfmt, typstyle, check-jsonschema, Pagefind and the rest.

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
- [`labyrinthe::books::content::index`](../content/index/README.md): Content index
- [`labyrinthe::books::platform::toolchain_image`](../platform/toolchain_image.md): Toolchain image
