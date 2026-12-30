---
fqn: labyrinthe::books::suggestions::accounts::suspension
title: Suspension
status: planned
milestone: suggestions
uses: []
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Suspension

`labyrinthe::books::suggestions::accounts::suspension`

| | |
| --- | --- |
| Status | Planned · Suggestions |
| Parent | [`labyrinthe::books::suggestions::accounts`](README.md) |

## Overview

The rules committee can suspend an account that sends spam or abuse, and lift the suspension.

## User stories

- As a member of the rules committee, I want to stop an account sending suggestions, so that spam doesn't bury real ones.

## Business rules

1. A suspended account can still read the rules, but can't suggest or report, and is told why.
2. Only the rules committee suspends an account or lifts a suspension.
3. Closing a suspended account doesn't end its suspension: if the same person signs in again, the account is suspended again, with the same reason.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
