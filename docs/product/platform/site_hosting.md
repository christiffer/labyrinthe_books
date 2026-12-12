# Site hosting

`labyrinthe::books::platform::site_hosting`

| | |
| --- | --- |
| Status | Planned · Later |
| Parent | [`labyrinthe::books::platform`](README.md) |

## Overview

Serving the released site from the cluster instead of GitHub Pages, on the same domain as the gateway.

## User stories

- As a reader, I want the site to know I'm signed in, so that it shows my suggestions and edit links that fit me.
- As the operator, I want the site, previews and gateway in one place, so that there is one domain and one deployment to look after.

## Business rules

1. Move when a feature needs it: same-origin sign-in on the site pages, the `main` edition site, or Pages' limits. Nothing in Phases 1 to 5 does.
2. `release.yml` deploys to the cluster instead of Pages; the release's zipped site and PDFs remain on GitHub as the fallback.
3. Old URLs on `christiffer.github.io/labyrinthe_books/` redirect to the new host.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::platform::hosting`](hosting.md): Hosting
- [`labyrinthe::books::ci::release`](../ci/release.md): Release

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::site::main_edition`](../site/main_edition.md): Upcoming edition site
