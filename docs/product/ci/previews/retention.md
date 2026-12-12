# Preview retention

`labyrinthe::books::ci::previews::retention`

| | |
| --- | --- |
| Status | Planned · Phase 1 · Foundations |
| Parent | [`labyrinthe::books::ci::previews`](README.md) |

## Overview

Previews are deleted some time after their PR closes.

## User stories

- As the operator, I want old previews cleaned up, so that storage doesn't grow forever.

## Business rules

1. Deleted 14 days after the PR is merged or closed (a workflow on `pull_request: closed`, plus a nightly sweep).
2. The preview of a merged PR is never the reference copy: the release is.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::platform::storage`](../../platform/storage.md): Storage

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
