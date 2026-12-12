# Index publishing

`labyrinthe::books::content::index::publish`

| | |
| --- | --- |
| Status | Planned · Read MCP |
| Parent | [`labyrinthe::books::content::index`](README.md) |

## Overview

The index ships with each release's site as `content-index.json`, and CI builds it on every check, so anyone (not only our services) can use it.

## User stories

- As someone building a tool for the club (a character builder, a bot), I want the rules as data, so that I don't scrape PDFs.

## Business rules

1. `devbox run site` copies the index into the site; `release.yml` publishes it with the release.
2. `devbox run check` builds it, so a change that breaks the index fails CI.
3. The format is versioned (`format_version`); a breaking change bumps it.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::site::pages`](../../site/pages/README.md): Site pages. The index ships inside the site bundle.
- [`labyrinthe::books::ci::check`](../../ci/check.md): Check

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::ci::release`](../../ci/release.md): Release
