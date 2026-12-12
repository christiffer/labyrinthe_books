# Compare

`labyrinthe::books::ci::compare`

| | |
| --- | --- |
| Status | Existing · changes planned in Suggestions |
| Parent | [`labyrinthe::books::ci`](README.md) |

## Overview

On PRs, the changed pages and the changes PDFs against the base branch, posted as one updated PR comment.

## User stories

- As a reviewer, I want to see which pages a PR changes, so that I can review the result.
- *Planned in Suggestions:* As a contributor without a GitHub account, I want to open the preview of my own suggestion, so that I can check it before it is merged.

## Business rules

1. *Planned in Suggestions:* The comment also links the PR's public previews (each changed book's PDF and changes PDF, and the site) beside the artifact links.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::build::changes_pdf`](../build/changes_pdf.md): Changes PDF
- [`labyrinthe::books::ci::previews`](previews/README.md): Public previews. Planned in Suggestions.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::gateway::proposals::pull_request`](../gateway/proposals/pull_request.md): Pull request
