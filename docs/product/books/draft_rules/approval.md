---
fqn: labyrinthe::books::draft_rules::approval
title: Status and approval
status: planned
milestone: draft_rules
uses:
  - labyrinthe::books::draft_rules::drafting
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Status and approval

`labyrinthe::books::draft_rules::approval`

| | |
| --- | --- |
| Status | Planned · Draft rules and review documents |
| Parent | [`labyrinthe::books::draft_rules`](README.md) |

## Overview

Each draft rule has one status, kept on the draft itself, from its first draft to its approval or rejection. Approval is given by the Labyrinthe Club for one revision of the wording, and recorded with the draft.

## User stories

- As a member of the rules committee, I want each draft's status in one place, so that the list of work and the documents always agree.
- As a member of the Labyrinthe Club, I want my approval tied to the wording I read, so that a later change can't slip in under it.

## Business rules

1. A draft rule's status is one of: draft (filed, not yet checked), ready for review, changes requested, approved, integrated, or rejected or withdrawn.
2. Only the rules committee changes a status, and the list of work and every document show the current one.
3. An approval is for one revision: who approved it for the Club, the date and the revision are recorded on the draft. A new revision after approval needs approving again.
4. Neither the committee's checks of a draft's wording nor a review of its proposal is an approval.
5. A rejected or withdrawn draft keeps its decision and its reason, and is never integrated.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::draft_rules::drafting`](drafting.md): Drafting a rule (planned: Draft rules and review documents)

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::draft_rules::integration`](integration.md): Integrating an approved rule (planned: Draft rules and review documents)
