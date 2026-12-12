# Upload

`labyrinthe::books::word::import::upload`

| | |
| --- | --- |
| Status | Planned · Phase 5 · Word |
| Parent | [`labyrinthe::books::word::import`](README.md) |

## Overview

A gateway page where a signed-in contributor uploads the `.docx`, with a summary and reason.

## User stories

- As a contributor, I want to upload in my browser, so that I need nothing installed.

## Business rules

1. `.docx` only, at most 20 MB.
2. Requires a contributor (signed in, terms accepted).

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::identity::login`](../../identity/login/README.md): Sign-in
- [`labyrinthe::books::gateway::abuse_controls`](../../gateway/abuse_controls/README.md): Abuse controls

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
