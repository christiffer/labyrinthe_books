# Submit a suggestion

`labyrinthe::books::site::suggest_edit::submit`

| | |
| --- | --- |
| Status | Planned · Suggestions |
| Parent | [`labyrinthe::books::site::suggest_edit`](README.md) |

## Overview

Sending the edit: a one-line summary, a reason, and agreement to the contribution terms if not yet given; the result is a proposal and its pull request.

## User stories

- As a contributor, I want to explain why, so that the committee understands my change.

## Business rules

1. Summary (max 72 characters) and reason are required.
2. Submitting shows the PR link and its preview link; the contributor follows the PR on GitHub (no account needed to read it).

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::gateway::proposals::create`](../../gateway/proposals/create.md): Create a proposal
- [`labyrinthe::books::identity::contribution_terms`](../../identity/contribution_terms.md): Contribution terms

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
