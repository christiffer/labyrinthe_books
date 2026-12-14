---
fqn: labyrinthe::books::chat::freshness
title: Up to date
status: planned
milestone: rules_in_chat
uses:
  - labyrinthe::books::releases
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Up to date

`labyrinthe::books::chat::freshness`

| | |
| --- | --- |
| Status | Planned · Rules in chat |
| Parent | [`labyrinthe::books::chat`](README.md) |

## Overview

A release reaches assistants' answers within a day. Freshness is measured by one indicator with a target.

## User stories

- As a member of the rules committee, I want a released correction in assistants' answers within a day of the release, so that a known mistake isn't repeated.

## Business rules

1. Measure: the time from a release until assistants are given its text.
2. Target: within 24 hours, for every release except trial releases, which never reach chat.
3. It is checked after every release, and a release that assistants aren't given within the target is reported.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::releases`](../releases/README.md): Releases

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
