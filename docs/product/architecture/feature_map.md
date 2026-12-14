---
fqn: labyrinthe::architecture::feature_map
title: Feature map
status: existing
uses:
  - labyrinthe::architecture::feature_pages
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Feature map

`labyrinthe::architecture::feature_map`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::architecture`](README.md) |

## Overview

The links between features are filled in automatically: each page shows its parent, its sub-features and the features that rely on it, and the first page shows the whole tree of features.

## User stories

- As a product owner, I want to see what relies on a feature, so that I know what a change to it affects.
- As a contributor, I want the links between pages kept for me, so that I only write what a feature does.

## Business rules

1. A page says only which features it uses and depends on; everything that follows from that is filled in for every page.
2. "Used by" is always the exact reverse of the uses and dependencies that name the feature.
3. A feature can't depend on itself, directly or through others.
4. Each page's status says whether the feature exists or is planned, and in which milestone, and a link to a planned feature names its milestone.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::architecture::feature_pages`](feature_pages.md): Feature pages

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::architecture::audit`](audit.md): Architecture audit
