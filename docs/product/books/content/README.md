---
fqn: labyrinthe::books::content
title: Rules content
status: existing
order: [catalogue, entries, writing, validation, cross_references, shared_content, glossary]
uses: []
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Rules content

`labyrinthe::books::content`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books`](../README.md) |
| Sub-features | [`labyrinthe::books::content::catalogue`](catalogue/README.md)<br>[`labyrinthe::books::content::entries`](entries/README.md)<br>[`labyrinthe::books::content::writing`](writing.md)<br>[`labyrinthe::books::content::validation`](validation.md)<br>[`labyrinthe::books::content::cross_references`](cross_references/README.md)<br>[`labyrinthe::books::content::shared_content`](shared_content.md)<br>[`labyrinthe::books::content::glossary`](glossary.md) |

## Overview

The rules themselves, written once and kept in a form that can be checked, compared and turned into any of the books' formats.

## User stories

- As a member of the rules committee, I want the rules kept in a consistent, structured way, so that mistakes are caught before readers see them.

## Business rules

1. Content and presentation are kept apart: a contributor writes what the rules say, never how they look.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
