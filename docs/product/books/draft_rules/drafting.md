---
fqn: labyrinthe::books::draft_rules::drafting
title: Drafting a rule
status: planned
milestone: draft_rules
uses:
  - labyrinthe::books::content::entries
  - labyrinthe::books::content::writing
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Drafting a rule

`labyrinthe::books::draft_rules::drafting`

| | |
| --- | --- |
| Status | Planned · Draft rules and review documents |
| Parent | [`labyrinthe::books::draft_rules`](README.md) |

## Overview

The rules committee files each draft rule on its list of work from a form that asks for everything a reviewer needs: what kind of change it is, where it goes, its wording in the form of the book it would join, and where it came from. A draft rule is one rule: a proposal that touches several books is one draft that names them all.

## User stories

- As a member of the rules committee, I want a form that asks for what a draft needs, so that no draft reaches review without its place, its source or its wording.
- As a member of the rules committee, I want to write a draft in its book's own form, so that it prints like the rest of the book and needs no second transcription when it is approved.
- As a reviewer, I want uncertain wording marked, so that I know what is a question and what is the proposal.

## Business rules

1. A draft rule is filed by the rules committee as one item on its list of work, marked as a draft rule and with every book it is about.
2. It says what kind of change it is: an addition, an amendment, a clarification or a removal.
3. It names where it goes: the book, and the chapter or entry it joins or changes. An amendment, a clarification or a removal names the passage it changes and says what is added, replaced or removed.
4. Its wording is written in the form of the book it joins: an entry as that book's entries are written, a table as its tables, with its costs, levels, limits and exceptions in full.
5. It records its source (an application, a sheet, a discussion), without naming any private person.
6. Wording that is unclear, cropped or missing in its source is marked as such, never guessed; a field the source leaves unstated is marked as unstated.
7. Each change to a draft's wording is a new, numbered revision, and the earlier revisions stay visible.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::entries`](../content/entries/README.md): Structured entries
- [`labyrinthe::books::content::writing`](../content/writing.md): Plain-text writing

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::draft_rules::approval`](approval.md): Status and approval (planned: Draft rules and review documents)
