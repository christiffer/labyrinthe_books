# GitHub App

`labyrinthe::books::gateway::github_app`

| | |
| --- | --- |
| Status | Planned · Phase 2 · Read |
| Parent | [`labyrinthe::books::gateway`](README.md) |

## Overview

A GitHub App installed only on this repository, which the gateway acts as: it creates branches, commits, pull requests and issues, and receives webhooks.

## User stories

- As a member of the rules committee, I want the service's access limited and visible, so that it can't do more than open suggestions.

## Business rules

1. Permissions: contents (write), pull requests (write), issues (write), metadata (read). Webhooks: push, release, pull_request, pull_request_review, pull_request_review_comment, issue_comment, workflow_run.
2. Branch protection on `main` must not list the App as a bypass actor; the App never pushes to `main` or to branches it didn't create.
3. Its commits are authored by the App's bot identity.
4. Installed in Phase 2 for webhooks and reading; it writes nothing until Phase 3.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::platform::secrets`](../platform/secrets.md): Secrets

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::gateway::content_sync`](content_sync.md): Content sync
- [`labyrinthe::books::gateway::proposals`](proposals/README.md): Proposals
- [`labyrinthe::books::gateway::proposals::pull_request`](proposals/pull_request.md): Pull request
- [`labyrinthe::books::gateway::proposals::status`](proposals/status.md): Proposal status
- [`labyrinthe::books::gateway::proposals::feedback`](proposals/feedback.md): Review feedback
- [`labyrinthe::books::gateway::proposals::withdraw`](proposals/withdraw.md): Withdraw a proposal
- [`labyrinthe::books::gateway::issues::report`](issues/report.md): Report an issue
- [`labyrinthe::books::gateway::issues::duplicates`](issues/duplicates.md): Duplicate detection
