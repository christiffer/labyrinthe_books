---
fqn: labyrinthe::books::review::documents
title: Review documents
status: planned
milestone: draft_rules
order: [one_page, collated]
uses:
  - labyrinthe::books::review::highlighted_changes
  - labyrinthe::books::suggestions::filing
  - labyrinthe::books::draft_rules
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Review documents

`labyrinthe::books::review::documents`

| | |
| --- | --- |
| Status | Planned · Draft rules and review documents |
| Parent | [`labyrinthe::books::review`](../README.md) |
| Sub-features | [`labyrinthe::books::review::documents::one_page`](one_page.md)<br>[`labyrinthe::books::review::documents::collated`](collated.md) |

## Overview

The rules committee marks the suggestions, problem reports and draft rules it is considering as under review, and gets documents of them that anyone can read without the committee's tools: one page for each, and every night a collated draft of the books with all of them in place. They are for meetings, for the Club and for sharing, before anything is proposed or approved. Later, the same marked changes could also be given as a word-processor document with tracked changes.

## User stories

- As a member of the rules committee, I want a document of what we are considering, so that I can share it with people who don't use our list of work.
- As a member of the Labyrinthe Club, I want to read the changes under consideration in the books themselves, so that I judge them as players will read them.

## Business rules

1. Only requests and draft rules the rules committee has marked as under review appear in the documents; removing the mark takes it out of the next ones.
2. Every document says that what it shows is not approved, with the date it was made and the release it is based on.
3. The documents are made from the requests and draft rules themselves: nothing is copied into them by hand, and they are never edited.
4. They aren't part of the site, the releases or the rules in chat.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::review::highlighted_changes`](../highlighted_changes.md): Highlighted changes
- [`labyrinthe::books::suggestions::filing`](../../suggestions/filing.md): Filing for the committee (planned: Suggestions)
- [`labyrinthe::books::draft_rules`](../../draft_rules/README.md): Draft rules (planned: Draft rules and review documents)

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::draft_rules`](../../draft_rules/README.md): Draft rules (planned: Draft rules and review documents)
