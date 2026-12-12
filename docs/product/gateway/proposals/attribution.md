# Attribution

`labyrinthe::books::gateway::proposals::attribution`

| | |
| --- | --- |
| Status | Planned · Phase 3 · Contribute |
| Parent | [`labyrinthe::books::gateway::proposals`](README.md) |

## Overview

Crediting the contributor in git history and on the PR.

## User stories

- As a contributor, I want credit for my change, so that my work is recognised.

## Business rules

1. The commit's author is the App's bot; a `Co-authored-by: <display name> <address>` trailer credits the contributor.
2. The address is the no-reply address unless the contributor opted in to their own email.
3. Release notes credit display names (via the PR body).

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::identity::contributors`](../../identity/contributors.md): Contributors

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::gateway::proposals::create`](create.md): Create a proposal
