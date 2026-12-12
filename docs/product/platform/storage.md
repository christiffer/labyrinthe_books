# Storage

`labyrinthe::books::platform::storage`

| | |
| --- | --- |
| Status | Planned · Suggestions · changes planned in Word round trip |
| Parent | [`labyrinthe::books::platform`](README.md) |

## Overview

A database for the gateway (contributors, and the proposals they submitted with their PRs) and an object store for previews.

## User stories

- As the operator, I want all state in two places, so that backup and restore are simple.

## Business rules

1. Database: PostgreSQL (or SQLite on a persistent volume while there is one replica).
2. Object store: S3-compatible (MinIO in the cluster), bucket `previews` (public read).
3. The repository checkout and the search index stay caches, rebuilt from GitHub on start.
4. *Planned in Word round trip:* A private `exports` bucket caches Word exports, served by signed URLs.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::platform::hosting`](hosting.md): Hosting
- [`labyrinthe::books::ci::previews`](../ci/previews/README.md): Public previews
- [`labyrinthe::books::ci::previews::retention`](../ci/previews/retention.md): Preview retention
- [`labyrinthe::books::platform::backups`](backups.md): Backups
- [`labyrinthe::books::word::export::metadata`](../word/export/metadata.md): Export metadata
