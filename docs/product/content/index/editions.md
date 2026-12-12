# Editions

`labyrinthe::books::content::index::editions`

| | |
| --- | --- |
| Status | Planned · Read MCP · changes planned in Suggestions |
| Parent | [`labyrinthe::books::content::index`](README.md) |

## Overview

The index exists for two editions: `released` (the latest release tag, what players play by) and `main` (the head of `main`, the rules as they stand after the latest merges).

## User stories

- As a player, I want answers from the released rules, so that I don't play by a change that hasn't been released.
- As a member of the rules committee, I want to ask about the rules as they are on `main`, so that I can check a change before releasing it.

## Business rules

1. Reading defaults to `released`; `main` is available on request.
2. When an entry's `main` text differs from `released`, tools can say it has changed since the release.
3. Every response that carries content names its edition and commit SHA.
4. *Planned in Suggestions:* Editing always reads and writes `main`; tools say when the released text differs.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::mcp::read`](../../mcp/read/README.md): Read tools
- [`labyrinthe::books::site::suggest_edit::editor`](../../site/suggest_edit/editor.md): Editor
- [`labyrinthe::books::mcp::write::get_editable_units`](../../mcp/write/get_editable_units.md): get_editable_units
