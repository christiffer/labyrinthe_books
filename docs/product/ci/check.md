# Check

`labyrinthe::books::ci::check`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::ci`](README.md) |

## Overview

`devbox run check` on PRs and pushes to `main`: the pre-commit hooks on all files, every book and the site, warnings failing (`STRICT=1`). It uploads the PDFs and the site as artifacts.

## User stories

- As a member of the rules committee, I want a broken change caught before merging, so that `main` always builds.

## Business rules

1. Every CI step builds with the same `VERSION`, `DATE` and `SOURCE_DATE_EPOCH`, so later steps reuse the PDFs it built.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::ci::pre_commit`](pre_commit.md): Pre-commit hooks
- [`labyrinthe::books::build::pdf`](../build/pdf.md): PDF build
- [`labyrinthe::books::site::pages`](../site/pages.md): Site pages
- [`labyrinthe::books::site::search`](../site/search.md): Site search
- [`labyrinthe::books::site::page_weight`](../site/page_weight.md): Page weight

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::ci::compare`](compare.md): Compare
