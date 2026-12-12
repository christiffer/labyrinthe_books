# Shared content

`labyrinthe::books::content::shared_content`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::content`](README.md) |

## Overview

Text two books print in full lives in one file, owned by one book and included by path in the others: `read()` in a chapter, an `<!-- include: … -->` line in Markdown, or another book's ability file as a post-8th table row (#161).

## User stories

- As a member of the rules committee, I want shared text changed in one place, so that the books can't drift apart.

## Business rules

1. A change to a shared file changes every book that includes it.
2. The file stays in its owner's folder; no symlinks.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::references`](references.md): References

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::content::prose`](prose.md): Markdown prose
- [`labyrinthe::books::build::changes_pdf`](../build/changes_pdf.md): Changes PDF
- [`labyrinthe::books::ci::labels`](../ci/labels.md): Labels
