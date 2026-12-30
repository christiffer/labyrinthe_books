---
fqn: labyrinthe::books::releases::release_notes
title: Release notes
status: existing
planned_changes: [suggestions]
uses:
  - labyrinthe::books::content::shared_content
  - labyrinthe::books::suggestions::accounts::credit
  - labyrinthe::books::suggestions::filing
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Release notes

`labyrinthe::books::releases::release_notes`

| | |
| --- | --- |
| Status | Existing · changes planned in Suggestions |
| Parent | [`labyrinthe::books::releases`](README.md) |

## Overview

Each release lists what changed since the last signed-off edition, grouped by book, with changes to the project itself listed separately. Proposals are sorted into those groups automatically.

## User stories

- As a member of the rules committee, I want release notes grouped by book without effort, so that players see what changed in the books they use.

## Business rules

1. A proposal that changes shared text is listed under every book that prints it.
2. *Planned in Suggestions:* A change that came from a suggestion or a report credits its contributor by the name it was sent under: "suggested by" for a suggestion, "reported by" for a report.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::shared_content`](../content/shared_content.md): Shared content
- [`labyrinthe::books::suggestions::accounts::credit`](../suggestions/accounts/credit.md): Credit (planned: Suggestions)
- [`labyrinthe::books::suggestions::filing`](../suggestions/filing.md): Filing for the committee (planned: Suggestions)

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
