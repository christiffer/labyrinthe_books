# Toolchain

`labyrinthe::books::build::toolchain`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::build`](README.md) |

## Overview

The pinned tools in `devbox.json`: Typst, fonts, yamlfmt, typstyle, check-jsonschema, Pagefind and the rest.

## User stories

- As a service that validates or builds, I want the exact tools CI uses, so that what I accept CI accepts.

## Business rules

1. Every service that formats, validates or renders uses these pinned versions, never its own.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::content::index`](../content/index/README.md): Content index
- [`labyrinthe::books::build::pdf`](pdf.md): PDF build
- [`labyrinthe::books::site::pages`](../site/pages.md): Site pages
- [`labyrinthe::books::platform::toolchain_image`](../platform/toolchain_image.md): Toolchain image
- [`labyrinthe::books::gateway::proposals::validate::format`](../gateway/proposals/validate/format.md): Format check
