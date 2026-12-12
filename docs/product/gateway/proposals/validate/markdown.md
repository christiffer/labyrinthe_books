# Markdown check

`labyrinthe::books::gateway::proposals::validate::markdown`

| | |
| --- | --- |
| Status | Planned · Phase 3 · Contribute |
| Parent | [`labyrinthe::books::gateway::proposals::validate`](README.md) |

## Overview

Catches the Markdown traps the rulebooks know: a line starting with `+ `, `- `, `* `, `#` or `1. ` that would become a list or heading, unbalanced emphasis, raw HTML other than the allowed `<glyph>` and include lines.

## User stories

- As a contributor who writes "+ 1 NAC", I want it kept as text, so that it doesn't turn into a bullet list.

## Business rules

1. Warning, with a one-click fix (escape it), when a new line would start a list or heading that the original didn't.
2. Error on raw HTML other than the allowed elements, and on an include line added or changed by a proposal.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
