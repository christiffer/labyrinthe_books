---
fqn: labyrinthe::books
title: Labyrinthe rulebooks
status: existing
order: [content, presentation, print, site, review, releases, conversion, architecture]
uses: []
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Labyrinthe rulebooks

`labyrinthe::books`

| | |
| --- | --- |
| Status | Existing |
| Sub-features | [`labyrinthe::books::content`](content/README.md)<br>[`labyrinthe::books::presentation`](presentation/README.md)<br>[`labyrinthe::books::print`](print/README.md)<br>[`labyrinthe::books::site`](site/README.md)<br>[`labyrinthe::books::review`](review/README.md)<br>[`labyrinthe::books::releases`](releases/README.md)<br>[`labyrinthe::books::conversion`](conversion/README.md)<br>[`labyrinthe::books::architecture`](architecture/README.md) |

## Overview

The Labyrinthe rulebooks as one product: the rules, kept as editable sources, and the printed books and web site made from them. Anyone may propose a change; the rules committee decides what is published.

## User stories

- As a player, I want the current rules in a form I can read and search, so that I can play by them.
- As a member of the rules committee, I want every proposed change shown to me as it will read before I accept it, so that nothing changes the rules without review.
- As a contributor, I want to propose a change to the rules without being a programmer, so that the books improve from the people who play.

## Business rules

1. There is one source of truth for the rules; the books and the web site are always made from it, never edited by hand.
2. Every change is proposed, previewed and reviewed before it is published.
3. The rules content stays © The Labyrinthe Club Ltd.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.

## How to read these pages

This is the product architecture: what the product does and why, in terms a player or the rules committee would use. It drives the technical design and implementation, and leaves them out: no file formats, tools, commands or code. If you wouldn't discuss it with a non-technical stakeholder, it belongs in the technical docs (`CLAUDE.md`, the folders' READMEs), not here.

Each feature has a page. Its **FQN** (fully qualified name) is its place in the hierarchy, `labyrinthe::books::<area>::<feature>::<sub-feature>`, in lower-case snake case, and the folders here follow it: a feature with sub-features is a folder with a `README.md`, a leaf is a `.md` file.

Every page has the same sections:

- **Overview**: what it is, in a few sentences.
- **User stories**: who wants it and why.
- **Business rules**: what must always hold.
- **Uses**: features it calls or builds on while it runs.
- **Depends on**: features that must be delivered before it can be.
- **Used by**: the reverse of Uses and Depends on.

A feature does one thing. When a page needs "and also", that is a sub-feature.

Each page starts with a short block of facts: its name, its status and the features it uses and depends on. The header, the links and the feature tree are filled in from those, and checked, so they can't fall out of step; edit the facts and the Overview, User stories and Business rules, not the rest. A user story reads "As a …, I want …, so that ….", and business rules are numbered.

## Feature tree

- [Labyrinthe rulebooks](README.md) `labyrinthe::books` (Existing)
  - [Rules content](content/README.md) `labyrinthe::books::content` (Existing)
    - [Book catalogue](content/catalogue.md) `labyrinthe::books::content::catalogue` (Existing)
    - [Structured entries](content/entries.md) `labyrinthe::books::content::entries` (Existing)
    - [Plain-text writing](content/writing.md) `labyrinthe::books::content::writing` (Existing)
    - [Content validation](content/validation.md) `labyrinthe::books::content::validation` (Existing)
    - [Cross-references](content/cross_references.md) `labyrinthe::books::content::cross_references` (Existing)
    - [Shared content](content/shared_content.md) `labyrinthe::books::content::shared_content` (Existing)
    - [Glossary](content/glossary.md) `labyrinthe::books::content::glossary` (Existing)
  - [Presentation](presentation/README.md) `labyrinthe::books::presentation` (Existing)
    - [House style](presentation/house_style.md) `labyrinthe::books::presentation::house_style` (Existing)
    - [Entry layouts](presentation/entry_layouts.md) `labyrinthe::books::presentation::entry_layouts` (Existing)
  - [Printed books](print/README.md) `labyrinthe::books::print` (Existing)
    - [Cover](print/cover.md) `labyrinthe::books::print::cover` (Existing)
    - [Index](print/index.md) `labyrinthe::books::print::index` (Existing)
  - [Web site](site/README.md) `labyrinthe::books::site` (Existing)
    - [Navigation](site/navigation.md) `labyrinthe::books::site::navigation` (Existing)
    - [Search](site/search.md) `labyrinthe::books::site::search` (Existing)
    - [Speed](site/speed.md) `labyrinthe::books::site::speed` (Existing)
  - [Change review](review/README.md) `labyrinthe::books::review` (Existing)
    - [Automatic checks](review/checks.md) `labyrinthe::books::review::checks` (Existing)
    - [Highlighted changes](review/highlighted_changes.md) `labyrinthe::books::review::highlighted_changes` (Existing)
    - [Preview](review/preview.md) `labyrinthe::books::review::preview` (Existing)
  - [Releases](releases/README.md) `labyrinthe::books::releases` (Existing)
    - [Release notes](releases/release_notes.md) `labyrinthe::books::releases::release_notes` (Existing)
  - [Rulebook conversion](conversion/README.md) `labyrinthe::books::conversion` (Existing)
    - [Starting a book](conversion/new_book.md) `labyrinthe::books::conversion::new_book` (Existing)
    - [Transcription](conversion/transcription.md) `labyrinthe::books::conversion::transcription` (Existing)
    - [Proofreading](conversion/proofreading.md) `labyrinthe::books::conversion::proofreading` (Existing)
  - [Product architecture](architecture/README.md) `labyrinthe::books::architecture` (Existing)
    - [Feature pages](architecture/feature_pages.md) `labyrinthe::books::architecture::feature_pages` (Existing)
    - [Feature map](architecture/feature_map.md) `labyrinthe::books::architecture::feature_map` (Existing)
    - [Architecture audit](architecture/audit.md) `labyrinthe::books::architecture::audit` (Existing)
