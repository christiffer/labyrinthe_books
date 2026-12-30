---
fqn: labyrinthe::architecture::feature_pages
title: Feature pages
status: existing
uses: []
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Feature pages

`labyrinthe::architecture::feature_pages`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::architecture`](README.md) |

## Overview

Each feature has a page in the same shape: what it is, who wants it and why, the rules it must always keep, and the features it relies on. Features nest: a product holds its areas, an area its features, a feature its sub-features, and each has a name that says where it sits.

## User stories

- As a reader of the architecture, I want every page laid out the same way, so that I know where to look for what a feature must do.
- As a product owner, I want each feature to do one thing, so that a decision about it doesn't affect more than it says.

## Business rules

1. A feature does one thing; when a page needs "and also", that is a sub-feature.
2. A user story says who wants the feature, what they want and why.
3. Business rules are numbered, so a decision can point at the rule it changes.
4. A feature's name gives its place in the hierarchy, and the page sits at that place.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::architecture::feature_map`](feature_map.md): Feature map
- [`labyrinthe::architecture::milestones`](milestones.md): Milestones
- [`labyrinthe::architecture::audit`](audit.md): Architecture audit
