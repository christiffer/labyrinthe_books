# Roles

`labyrinthe::books::identity::roles`

| | |
| --- | --- |
| Status | Planned · Phase 3 · Contribute |
| Parent | [`labyrinthe::books::identity`](README.md) |

## Overview

`reader` (anyone, signed in or not), `contributor` (signed in and has accepted the terms: may propose and report), `committee` (a member of the rules committee: also approves contributors in approval mode, suspends accounts and sees the audit log) and `suspended`.

## User stories

- As a member of the rules committee, I want to suspend someone abusing the service, so that they can't open more pull requests.

## Business rules

1. Anyone who signs in and accepts the contribution terms is a contributor (in the default `open` access mode).
2. Committee members are set by the operator; the first is configured at deploy. The role mirrors the committee: it grants nothing on GitHub, where merge rights are managed separately.
3. A suspended contributor's open proposals stay open on GitHub for the committee to decide.
4. Merging is not a gateway role: the committee merges on GitHub.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::identity::contributors`](contributors.md): Contributors
- [`labyrinthe::books::identity::access`](access.md): Contributor access
- [`labyrinthe::books::gateway::abuse_controls`](../gateway/abuse_controls/README.md): Abuse controls
