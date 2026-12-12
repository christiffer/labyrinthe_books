# Labels

`labyrinthe::books::ci::labels`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::ci`](README.md) |

## Overview

`label.yml` adds `book: <book>` and `framework` labels to each PR (`scripts/pr-labels.sh`), which the release notes group by. A book that includes a changed file from another book gets its label too.

## User stories

- As a member of the rules committee, I want PRs labelled by book automatically, so that release notes are grouped without effort.

## Business rules

1. Labels are only added, never removed.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::shared_content`](../content/shared_content.md): Shared content

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::ci::release`](release.md): Release
