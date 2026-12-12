# Labels

`labyrinthe::books::ci::labels`

| | |
| --- | --- |
| Status | Existing · changes planned in Suggestions |
| Parent | [`labyrinthe::books::ci`](README.md) |

## Overview

`label.yml` adds `book: <book>` and `framework` labels to each PR (`scripts/pr-labels.sh`), which the release notes group by.

## User stories

- As a member of the rules committee, I want PRs labelled by book automatically, so that release notes are grouped without effort.

## Business rules

1. *Planned in Suggestions:* Suggestion PRs also carry `suggestion` and `via: …` labels, set by the gateway when it opens them.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::gateway::proposals::pull_request`](../gateway/proposals/pull_request.md): Pull request
