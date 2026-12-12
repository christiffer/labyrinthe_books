# Validation

`labyrinthe::books::gateway::proposals::validate`

| | |
| --- | --- |
| Status | Planned · Phase 3 · Contribute |
| Parent | [`labyrinthe::books::gateway::proposals`](../README.md) |
| Sub-features | [`labyrinthe::books::gateway::proposals::validate::scope`](scope.md)<br>[`labyrinthe::books::gateway::proposals::validate::schema`](schema.md)<br>[`labyrinthe::books::gateway::proposals::validate::format`](format.md)<br>[`labyrinthe::books::gateway::proposals::validate::markdown`](markdown.md)<br>[`labyrinthe::books::gateway::proposals::validate::references`](references.md)<br>[`labyrinthe::books::gateway::proposals::validate::glossary`](glossary.md) |

## Overview

The checks a proposal must pass, each a sub-feature, each giving errors (block) or warnings (shown).

## User stories

- As a member of the rules committee, I want problems caught before a PR exists, so that suggestion PRs arrive green.

## Business rules

1. The result lists each finding with its unit, its check, error or warning, and a plain-language message.
2. CI still runs on the PR; validation is a fast first pass, not a replacement.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::gateway::proposals::preview`](../preview.md): Proposal preview
- [`labyrinthe::books::gateway::proposals::create`](../create.md): Create a proposal
- [`labyrinthe::books::gateway::proposals::revise`](../revise.md): Revise a proposal
