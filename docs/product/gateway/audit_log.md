# Audit log

`labyrinthe::books::gateway::audit_log`

| | |
| --- | --- |
| Status | Planned · Phase 3 · Contribute |
| Parent | [`labyrinthe::books::gateway`](README.md) |

## Overview

A record of every sign-in, approval, role change, proposal, revision, withdrawal and issue, with who, when and through which channel.

## User stories

- As a member of the rules committee, I want to see what an account did, so that I can deal with misuse fairly.

## Business rules

1. Append-only; visible to the committee.
2. Kept 2 years, then deleted.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::platform::storage`](../platform/storage.md): Storage

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::gateway::proposals::create`](proposals/create.md): Create a proposal
