# Storage

`labyrinthe::books::platform::storage`

| | |
| --- | --- |
| Status | Planned · Phase 1 · Foundations |
| Parent | [`labyrinthe::books::platform`](README.md) |

## Overview

A database for the gateway (contributors, proposals, audit log, export records) and an object store for previews and Word exports.

## User stories

- As the operator, I want all state in two places, so that backup and restore are simple.

## Business rules

1. Database: PostgreSQL (or SQLite on a persistent volume while there is one replica).
2. Object store: S3-compatible (MinIO in the cluster), buckets `previews` (public read) and `exports` (private, signed URLs).
3. The repository checkout and the search index are caches, rebuilt from GitHub on start.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::ci::previews`](../ci/previews/README.md): Public previews
- [`labyrinthe::books::ci::previews::retention`](../ci/previews/retention.md): Preview retention
- [`labyrinthe::books::platform::hosting`](hosting.md): Hosting
- [`labyrinthe::books::platform::backups`](backups.md): Backups
- [`labyrinthe::books::gateway::audit_log`](../gateway/audit_log.md): Audit log
- [`labyrinthe::books::word::export::metadata`](../word/export/metadata.md): Export metadata
