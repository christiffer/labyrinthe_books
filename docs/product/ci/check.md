# Check

`labyrinthe::books::ci::check`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::ci`](README.md) |

## Overview

`devbox run check` on PRs and pushes to `main`: pre-commit hooks, every book and the site, warnings failing.

## User stories

- As a member of the rules committee, I want a broken change caught before merging, so that `main` always builds.

## Business rules

None beyond its parent's.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::build::pdf`](../build/pdf.md): PDF build
- [`labyrinthe::books::site::pages`](../site/pages.md): Site pages
- [`labyrinthe::books::content::schemas`](../content/schemas.md): Schemas

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::content::index::publish`](../content/index/publish.md): Index publishing
- [`labyrinthe::books::ci::previews::upload`](previews/upload.md): Preview upload
