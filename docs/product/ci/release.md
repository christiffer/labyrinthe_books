# Release

`labyrinthe::books::ci::release`

| | |
| --- | --- |
| Status | Existing · changes planned in Read MCP |
| Parent | [`labyrinthe::books::ci`](README.md) |

## Overview

`release.yml`: tags `vYY.MM.N`, publishes the PDFs, changes PDFs and site, and deploys the site to GitHub Pages.

## User stories

- As a player, I want numbered releases, so that everyone plays by the same rules.

## Business rules

1. *Planned in Read MCP:* Publishes `content-index.json` with the release and in the deployed site.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::index::publish`](../content/index/publish.md): Index publishing. Planned in Read MCP.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
