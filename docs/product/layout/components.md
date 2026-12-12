# Components

`labyrinthe::books::layout::components`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::layout`](README.md) |

## Overview

`books/lib/components.typ`: one layout per kind of data file: classes, races, powers, post-8th ability and race tables, level and cost tables, features, levelled entries, stat entries and guilds.

## User stories

- As a member of the rules committee, I want an entry's layout set once for its kind, so that every class or power in every book reads the same way.

## Business rules

1. Each data type has one component, which every book uses.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::data_files`](../content/data_files.md): Data files
- [`labyrinthe::books::content::prose`](../content/prose.md): Markdown prose
- [`labyrinthe::books::content::references`](../content/references.md): References
- [`labyrinthe::books::layout::theme`](theme.md): Theme

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::build::pdf`](../build/pdf.md): PDF build
- [`labyrinthe::books::site::pages`](../site/pages.md): Site pages
