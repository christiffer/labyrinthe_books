# Backups

`labyrinthe::books::platform::backups`

| | |
| --- | --- |
| Status | Planned · Phase 3 · Contribute |
| Parent | [`labyrinthe::books::platform`](README.md) |

## Overview

Regular backups of the database. Previews and exports are rebuildable and not backed up.

## User stories

- As the operator, I want to restore contributors and proposals after a disk failure, so that nobody loses their history.

## Business rules

1. Nightly database backup kept off the cluster; a restore is tested before Phase 3 goes live.
2. A lost database loses no rules content: every accepted change is already a pull request on GitHub.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::platform::storage`](storage.md): Storage

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
