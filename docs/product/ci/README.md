# Continuous integration

`labyrinthe::books::ci`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::books`](../README.md) |
| Sub-features | [`labyrinthe::books::ci::pre_commit`](pre_commit.md)<br>[`labyrinthe::books::ci::check`](check.md)<br>[`labyrinthe::books::ci::compare`](compare.md)<br>[`labyrinthe::books::ci::labels`](labels.md)<br>[`labyrinthe::books::ci::release`](release.md) |

## Overview

Git hooks and GitHub Actions workflows: checks on every commit and PR, the PR's rendered comparison, labels and releases.

## User stories

- As a member of the rules committee, I want every PR checked and previewed automatically, so that I review content, not builds.

## Business rules

None of its own; see its sub-features.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
