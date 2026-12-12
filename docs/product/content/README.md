# Rules content

`labyrinthe::books::content`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books`](../README.md) |
| Sub-features | [`labyrinthe::books::content::books`](books.md)<br>[`labyrinthe::books::content::data_files`](data_files.md)<br>[`labyrinthe::books::content::prose`](prose.md)<br>[`labyrinthe::books::content::schemas`](schemas.md)<br>[`labyrinthe::books::content::references`](references.md)<br>[`labyrinthe::books::content::shared_content`](shared_content.md)<br>[`labyrinthe::books::content::glossary`](glossary.md) |

## Overview

The rules as sources: data files, Markdown text and Typst chapters under `books/`, with the conventions that keep them consistent.

## User stories

- As a member of the rules committee, I want the rules held as structured sources, so that they stay consistent and can be checked automatically.

## Business rules

1. Content follows the conventions in `CLAUDE.md`; these pages summarise them.
2. Framework changes use the content as it is; rules-content problems go to an issue, not into a framework PR.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
