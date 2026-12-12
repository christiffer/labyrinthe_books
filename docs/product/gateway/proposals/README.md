# Proposals

`labyrinthe::books::gateway::proposals`

| | |
| --- | --- |
| Status | Planned · Suggestions |
| Parent | [`labyrinthe::books::gateway`](../README.md) |
| Sub-features | [`labyrinthe::books::gateway::proposals::preview`](preview.md)<br>[`labyrinthe::books::gateway::proposals::create`](create.md)<br>[`labyrinthe::books::gateway::proposals::validate`](validate/README.md)<br>[`labyrinthe::books::gateway::proposals::pull_request`](pull_request.md)<br>[`labyrinthe::books::gateway::proposals::attribution`](attribution.md) |

## Overview

A proposal is one contributor's change to one or more units, with a summary and a reason. It becomes one pull request; from then on it is the committee's.

## User stories

- As a contributor, I want to describe my change once and have it reach the committee as a pull request, so that I don't deal with git.
- As a member of the rules committee, I want suggestions as ordinary PRs, so that I can fix them up, merge or close them in my usual flow.

## Business rules

1. One proposal = one branch = one pull request.
2. A proposal changes units only: no files are added, removed or renamed.
3. Once the PR is open, the gateway's part is done: the committee fixes up, merges or closes it on GitHub, and the contributor follows the PR (public) there. The gateway tracks no status and sends no notifications.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::gateway::github_app`](../github_app.md): GitHub App
- [`labyrinthe::books::identity::contributors`](../../identity/contributors.md): Contributors
- [`labyrinthe::books::gateway::abuse_controls::contribution_limits`](../abuse_controls/contribution_limits.md): Contribution limits

## Depends on

Features that must be delivered before it can be.

- [`labyrinthe::books::content::index::units`](../../content/index/units/README.md): Units
- [`labyrinthe::books::ci::previews`](../../ci/previews/README.md): Public previews
- [`labyrinthe::books::identity::login`](../../identity/login/README.md): Sign-in

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::site::suggest_edit`](../../site/suggest_edit/README.md): Suggest an edit
- [`labyrinthe::books::mcp::write`](../../mcp/write/README.md): Write tools
- [`labyrinthe::books::word`](../../word/README.md): Word round trip
