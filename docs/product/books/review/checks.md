---
fqn: labyrinthe::books::review::checks
title: Automatic checks
status: existing
uses:
  - labyrinthe::books::content::validation
  - labyrinthe::books::content::cross_references
  - labyrinthe::books::print
  - labyrinthe::books::site
  - labyrinthe::architecture::audit
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Automatic checks

`labyrinthe::books::review::checks`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books::review`](README.md) |

## Overview

Every proposed change is tidied and checked as it is written and again when it is proposed: entries are validated, references resolved, the product architecture audited, and every book and the site are made from it.

## User stories

- As a member of the rules committee, I want a broken change caught before it is accepted, so that the published rules always work.
- As a contributor, I want formatting done for me, so that review is about content.

## Business rules

1. Any problem, even a warning, stops the change from being accepted.
2. The checks a contributor runs are the same as the project's.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::validation`](../content/validation.md): Content validation
- [`labyrinthe::books::content::cross_references`](../content/cross_references/README.md): Cross-references
- [`labyrinthe::books::print`](../print/README.md): Printed books
- [`labyrinthe::books::site`](../site/README.md): Web site
- [`labyrinthe::architecture::audit`](../../architecture/audit.md): Architecture audit

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::review::preview`](preview.md): Preview
- [`labyrinthe::books::suggestions::before_sending`](../suggestions/before_sending.md): Checks before sending (planned: Suggestions)
- [`labyrinthe::books::suggestions::becoming_a_proposal`](../suggestions/becoming_a_proposal.md): Becoming a proposal (planned: Suggestions)
