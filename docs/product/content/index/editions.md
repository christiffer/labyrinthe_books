# Editions

`labyrinthe::books::content::index::editions`

| | |
| --- | --- |
| Status | Planned · Phase 1 · Foundations |
| Parent | [`labyrinthe::books::content::index`](README.md) |

## Overview

The index exists for two editions: `released` (the latest release tag, what players play by) and `main` (the head of `main`, what edits are made against).

## User stories

- As a player, I want answers from the released rules, so that I don't play by a change that hasn't been released.
- As a contributor, I want to edit the latest text, so that I don't propose a change that was already made.

## Business rules

1. Reading defaults to `released`; editing always reads and writes `main`.
2. When a unit's `main` text differs from `released`, tools show both and say it has changed since the release.
3. Every response that carries content names its edition and commit SHA.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::site::main_edition`](../../site/main_edition.md): Upcoming edition site
- [`labyrinthe::books::site::suggest_edit::editor`](../../site/suggest_edit/editor.md): Editor
- [`labyrinthe::books::mcp::read`](../../mcp/read/README.md): Read tools
