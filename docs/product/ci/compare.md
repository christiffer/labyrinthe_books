# Compare

`labyrinthe::books::ci::compare`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::ci`](README.md) |

## Overview

On PRs, the changed pages and the changes PDFs against the base branch, posted as one updated PR comment.

## User stories

- As a reviewer, I want to see which pages a PR changes, so that I can review the result.

## Business rules

None beyond its parent's.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::build::changes_pdf`](../build/changes_pdf.md): Changes PDF

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::ci::previews`](previews/README.md): Public previews
- [`labyrinthe::books::ci::previews::links`](previews/links.md): Preview links
- [`labyrinthe::books::gateway::proposals::pull_request`](../gateway/proposals/pull_request.md): Pull request
