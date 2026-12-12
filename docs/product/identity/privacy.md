# Privacy

`labyrinthe::books::identity::privacy`

| | |
| --- | --- |
| Status | Planned · Phase 3 · Contribute |
| Parent | [`labyrinthe::books::identity`](README.md) |

## Overview

What personal data is held (provider subject, email, display name, proposals, audit entries), the privacy notice, and export or deletion on request.

## User stories

- As a contributor, I want to know what is kept about me and be able to have it removed, so that I can trust the service.

## Business rules

1. Data held is only what the features need; no tracking or analytics of readers.
2. Deleting an account removes personal data from the gateway; contributions already in git history remain, credited to the display name (and email only if opted in).
3. Audit entries of a deleted account keep an anonymous ID.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
