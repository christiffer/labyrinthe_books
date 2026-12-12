# Release

`labyrinthe::books::ci::release`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::ci`](README.md) |

## Overview

`release.yml`: tags the next `vYY.MM.N` (`scripts/next-version.sh`) or takes a pushed tag, publishes every book's PDF, its changes PDF since the previous release and the zipped site, with notes grouped by book and framework (`scripts/release-notes.sh`), and deploys the site to GitHub Pages.

## User stories

- As a player, I want numbered releases, so that everyone plays by the same rules.

## Business rules

1. Versions are CalVer `vYY.MM.N`, N counting the releases in the month.
2. A pre-release isn't deployed to GitHub Pages.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::build::pdf`](../build/pdf.md): PDF build
- [`labyrinthe::books::build::changes_pdf`](../build/changes_pdf.md): Changes PDF
- [`labyrinthe::books::site::pages`](../site/pages.md): Site pages
- [`labyrinthe::books::site::search`](../site/search.md): Site search
- [`labyrinthe::books::site::page_weight`](../site/page_weight.md): Page weight
- [`labyrinthe::books::ci::labels`](labels.md): Labels

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
