# Shared content

`labyrinthe::books::content::shared_content`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::content`](README.md) |

## Overview

Text two books print in full lives in one file, owned by one book and included by path in the others (#161).

## User stories

- As a member of the rules committee, I want shared text changed in one place, so that the books can't drift apart.

## Business rules

1. A change to a shared file changes every book that includes it.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::gateway::proposals::validate::scope`](../gateway/proposals/validate/scope.md): Scope check
