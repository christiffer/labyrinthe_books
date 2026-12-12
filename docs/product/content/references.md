# References

`labyrinthe::books::content::references`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::content`](README.md) |

## Overview

Every heading, power and post-8th ability is a target `<book>:<slug>`; prose links to it with `#slug` or `#book:slug`, and a chapter with `xref()` (#36). In a PDF a reference within the book prints the target's page; on the site any reference is a link. `devbox run targets` lists a book's targets.

## User stories

- As a reader, I want "see Stackable Glyphs" to take me to it, so that I can follow the rules across sections and books.

## Business rules

1. Slugs are derived from titles, so renaming a title renames its target; an `id:` or label overrides it.
2. A reference to a book in the document with no such target fails the build, and so does a slug two targets in one book share.
3. A reference to another book is plain text in a PDF, and to a book not in the repository yet is plain text everywhere.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::content::prose`](prose.md): Markdown prose
- [`labyrinthe::books::content::shared_content`](shared_content.md): Shared content
- [`labyrinthe::books::layout::components`](../layout/components.md): Components
- [`labyrinthe::books::build::pdf`](../build/pdf.md): PDF build
- [`labyrinthe::books::site::pages`](../site/pages.md): Site pages
