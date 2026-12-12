# Identity

`labyrinthe::books::identity`

| | |
| --- | --- |
| Status | Planned · Phase 3 · Contribute |
| Parent | [`labyrinthe::books`](../README.md) |
| Sub-features | [`labyrinthe::books::identity::login`](login/README.md)<br>[`labyrinthe::books::identity::sessions`](sessions.md)<br>[`labyrinthe::books::identity::contributors`](contributors.md)<br>[`labyrinthe::books::identity::roles`](roles.md)<br>[`labyrinthe::books::identity::access`](access.md)<br>[`labyrinthe::books::identity::contribution_terms`](contribution_terms.md)<br>[`labyrinthe::books::identity::privacy`](privacy.md) |

## Overview

Who someone is and what they may do: sign-in, sessions, contributor profiles, roles, terms and privacy.

## User stories

- As a member of the rules committee, I want to know who proposed a change and be able to stop abuse, so that opening contributions up doesn't open the door to spam.

## Business rules

1. Reading never needs identity. Proposing, reporting and the Word import do, and are open to anyone who signs in and accepts the terms.
2. Identity is the gateway's own; contributors need no GitHub account.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
