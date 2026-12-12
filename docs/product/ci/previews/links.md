# Preview links

`labyrinthe::books::ci::previews::links`

| | |
| --- | --- |
| Status | Planned · Phase 1 · Foundations |
| Parent | [`labyrinthe::books::ci::previews`](README.md) |

## Overview

The PR's compare comment gains public links beside the existing artifact links, and the preview URL is predictable from the PR number, so the gateway can link to it.

## User stories

- As a reviewer, I want one link that opens the changes PDF in my browser, so that I don't download a zip.

## Business rules

1. URL pattern: `https://<previews host>/pr/<n>/` with an index page listing the files.
2. The index page shows the commit it was built from, so a stale preview is visible.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::ci::compare`](../compare.md): Compare

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::gateway::proposals::status`](../../gateway/proposals/status.md): Proposal status
