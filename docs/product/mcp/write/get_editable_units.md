# get_editable_units

`labyrinthe::books::mcp::write::get_editable_units`

| | |
| --- | --- |
| Status | Planned · Suggestions |
| Parent | [`labyrinthe::books::mcp::write`](README.md) |

## Overview

An entry's units on `main`: each address, kind and current source text, and the commit they were read at; what `preview_change` and `propose_change` take.

## User stories

- As an assistant, I want the exact source text of an entry, so that I edit it accurately.

## Business rules

1. Always the `main` edition; says when the released text differs.
2. An entry with no units says it can't be edited and offers `report_rules_issue`.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::content::index::units`](../../content/index/units/README.md): Units
- [`labyrinthe::books::content::index::editions`](../../content/index/editions.md): Editions

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
