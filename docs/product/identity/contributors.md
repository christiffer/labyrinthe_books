# Contributors

`labyrinthe::books::identity::contributors`

| | |
| --- | --- |
| Status | Planned · Phase 3 · Contribute |
| Parent | [`labyrinthe::books::identity`](README.md) |

## Overview

A contributor's profile: display name, attribution preference, role, terms accepted, and their proposals.

## User stories

- As a contributor, I want to choose the name my changes are credited to, so that I'm credited the way I like.

## Business rules

1. Display name defaults to the Google profile name and can be changed; it appears on pull requests.
2. Email is private by default: commits credit a no-reply address (`<id>@users.noreply.<gateway host>`) unless the contributor opts in to their own.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::identity::roles`](roles.md): Roles

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::identity::login`](login/README.md): Sign-in
- [`labyrinthe::books::gateway::proposals`](../gateway/proposals/README.md): Proposals
- [`labyrinthe::books::gateway::proposals::attribution`](../gateway/proposals/attribution.md): Attribution
