# Pull request

`labyrinthe::books::gateway::proposals::pull_request`

| | |
| --- | --- |
| Status | Planned · Phase 3 · Contribute |
| Parent | [`labyrinthe::books::gateway::proposals`](README.md) |

## Overview

Creating the branch, commit and pull request for a proposal.

## User stories

- As a member of the rules committee, I want suggestion PRs to look like any other content PR with the context I need, so that I can review them in my usual flow.

## Business rules

1. Branch `suggest/<proposal id>-<short slug>` from the `main` commit the edits were validated against.
2. Title: the contributor's summary. Body: who (display name) and through which channel, the reason, each unit changed with its entry link on the site, validation warnings, and a link to the proposal page.
3. Labels: `suggestion` and `via: mcp` / `via: site` / `via: word` (and `first suggestion`, see New contributors); `ci::labels` adds the `book:` labels as for any PR.
4. Opened ready for review, not as a draft.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::gateway::github_app`](../github_app.md): GitHub App
- [`labyrinthe::books::ci::labels`](../../ci/labels.md): Labels
- [`labyrinthe::books::ci::compare`](../../ci/compare.md): Compare
- [`labyrinthe::books::ci::previews`](../../ci/previews/README.md): Public previews

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::gateway::proposals::create`](create.md): Create a proposal
- [`labyrinthe::books::gateway::proposals::revise`](revise.md): Revise a proposal
- [`labyrinthe::books::gateway::abuse_controls::new_contributors`](../abuse_controls/new_contributors.md): New contributors
