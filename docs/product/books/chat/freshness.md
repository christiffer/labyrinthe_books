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

A release, or a change accepted since the last one, reaches assistants' answers within minutes. Freshness is measured by one indicator with a target.

## User stories

- As a member of the rules committee, I want a released correction in assistants' answers within minutes, so that a known mistake isn't repeated.

## Business rules

1. Service level indicator: the time from a release, or from accepting a change, until assistants are given the new text.
2. Target: within 15 minutes, for at least 95% of releases and accepted changes.
3. The indicator isn't measured yet.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::releases`](../releases/README.md): Releases

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
