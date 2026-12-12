# Upcoming edition site

`labyrinthe::books::site::main_edition`

| | |
| --- | --- |
| Status | Planned · Later |
| Parent | [`labyrinthe::books::site`](README.md) |

## Overview

A second copy of the site built from `main` on every merge ("upcoming changes"), clearly marked as unreleased, beside the released site.

## User stories

- As a contributor, I want to read the rules as they stand after the latest merges, so that I don't suggest a fix that has already been made.
- As a player, I want to see what the next release will change, so that I'm ready for it.

## Business rules

1. Every page carries a banner saying it is unreleased and linking to the same page in the released site.
2. Excluded from search engines; the released site is the one to cite.
3. Suggest an edit links from here edit the same `main` text, so the editor shows no "changed since release" surprise.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::site::pages`](pages.md): Site pages
- [`labyrinthe::books::platform::site_hosting`](../platform/site_hosting.md): Site hosting
- [`labyrinthe::books::content::index::editions`](../content/index/editions.md): Editions

## Depends on

Features that must be delivered before it can be.

- [`labyrinthe::books::platform::site_hosting`](../platform/site_hosting.md): Site hosting

## Used by

Features that use or depend on this one.

None.
