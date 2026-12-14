---
fqn: labyrinthe::architecture
title: Product architecture
status: existing
order: [feature_pages, feature_map, milestones, audit]
uses: []
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Product architecture

`labyrinthe::architecture`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe`](../README.md) |
| Sub-features | [`labyrinthe::architecture::feature_pages`](feature_pages.md)<br>[`labyrinthe::architecture::feature_map`](feature_map.md)<br>[`labyrinthe::architecture::milestones`](milestones.md)<br>[`labyrinthe::architecture::audit`](audit.md) |

## Overview

A plain-language description of what each product does and why, one page per feature, which its product owner (the people who decide what it does) and its contributors agree on before anything is built or changed. It covers everything built for Labyrinthe, one product at a time. It drives the technical design; it doesn't describe it.

## User stories

- As a product owner (for the rulebooks, the rules committee), I want what the product does written down in terms I understand, so that I decide what it should do without reading code.
- As a contributor, I want to know what a feature must do and what it relies on, so that what I build matches what was agreed.

## Business rules

1. The architecture is written for non-technical readers: no file formats, tools, commands or code.
2. It describes what the product does now, and what is agreed to be built next, grouped into milestones; a planned feature is marked as planned until it exists.
3. Every product built for Labyrinthe is described in it, as a product of its own.
4. A change that adds or changes something a stakeholder would notice updates the architecture in the same proposal.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
