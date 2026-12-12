# Preview upload

`labyrinthe::books::ci::previews::upload`

| | |
| --- | --- |
| Status | Planned · Phase 1 · Foundations |
| Parent | [`labyrinthe::books::ci::previews`](README.md) |

## Overview

A step after `check` uploads the PR's `<book>.pdf`, `<book>-changes.pdf` for each changed book, and the site, to `previews/pr-<n>/` in the preview store.

## User stories

- As CI, I want to reuse what `check` built, so that previews cost no extra build.

## Business rules

1. Each push replaces the PR's previous preview atomically (upload to a new prefix, then switch).
2. Uses a write-only upload token held as a repository secret.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::ci::check`](../check.md): Check
- [`labyrinthe::books::build::changes_pdf`](../../build/changes_pdf.md): Changes PDF
- [`labyrinthe::books::platform::secrets`](../../platform/secrets.md): Secrets

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
