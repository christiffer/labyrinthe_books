# Compare

`labyrinthe::books::ci::compare`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::ci`](README.md) |

## Overview

`devbox run compare [ref]` renders a base ref in a temporary worktree and compares the PDFs page by page. On PRs, CI compares with the base branch, builds the changed books' changes PDFs, uploads each changed book's PDF and changes PDF unzipped, and posts it all as one PR comment, updated on each push.

## User stories

- As a reviewer, I want to see which pages a PR changes, so that I can review the result.
- As a maintainer, I want to confirm that a restructuring renders identically, so that it can't change the rules by accident.

## Business rules

1. A PR that touches the change-marking code or the toolchain gets changes PDFs for every book.
2. `RENAMED="old=new"` pairs up a renamed book's PDFs.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::build::pdf`](../build/pdf.md): PDF build
- [`labyrinthe::books::build::changes_pdf`](../build/changes_pdf.md): Changes PDF
- [`labyrinthe::books::ci::check`](check.md): Check

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
