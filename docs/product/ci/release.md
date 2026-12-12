# Release

`labyrinthe::books::ci::release`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::ci`](README.md) |

## Overview

`release.yml`: tags `vYY.MM.N`, publishes the PDFs, changes PDFs and site, and deploys the site to GitHub Pages.

## User stories

- As a player, I want numbered releases, so that everyone plays by the same rules.

## Business rules

None beyond its parent's.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::platform::site_hosting`](../platform/site_hosting.md): Site hosting
- [`labyrinthe::books::gateway::proposals::status`](../gateway/proposals/status.md): Proposal status
