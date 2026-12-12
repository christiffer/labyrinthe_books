# Toolchain

`labyrinthe::books::build::toolchain`

| | |
| --- | --- |
| Status | Existing · changes planned in Read MCP |
| Parent | [`labyrinthe::books::build`](../README.md) |
| Sub-features | [`labyrinthe::books::build::toolchain::image`](image.md) |

## Overview

The pinned tools in `devbox.json`: Typst, fonts, yamlfmt, typstyle, check-jsonschema, Pagefind and the rest.

## User stories

- As a member of the rules committee, I want everyone's builds to match CI's, so that a PDF built locally is the PDF that will be released.

## Business rules

1. Always build through Devbox, never with system tools, so that system fonts and versions can't leak into a PDF.
2. *Planned in Read MCP:* The gateway builds and checks with these pinned versions too, through the toolchain image.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::build::pdf`](../pdf.md): PDF build
- [`labyrinthe::books::site::pages`](../../site/pages/README.md): Site pages
- [`labyrinthe::books::content::index`](../../content/index/README.md): Content index
- [`labyrinthe::books::build::toolchain::image`](image.md): Toolchain image
- [`labyrinthe::books::gateway::proposals::validate::format`](../../gateway/proposals/validate/format.md): Format check
