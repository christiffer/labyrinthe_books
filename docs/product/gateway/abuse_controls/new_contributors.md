# New contributors

`labyrinthe::books::gateway::abuse_controls::new_contributors`

| | |
| --- | --- |
| Status | Planned · Phase 3 · Contribute |
| Parent | [`labyrinthe::books::gateway::abuse_controls`](README.md) |

## Overview

Tighter limits until a contributor has had a proposal merged, since anyone can sign in.

## User stories

- As a member of the rules committee, I want a brand-new account unable to open many PRs at once, so that a spammer does little damage before being suspended.

## Business rules

1. Until their first merged proposal: 2 open proposals and 5 proposals or issues a day.
2. Their PRs get the `first suggestion` label, so the committee can spot and welcome them.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::gateway::proposals::pull_request`](../proposals/pull_request.md): Pull request

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
