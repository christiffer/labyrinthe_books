# report_rules_issue

`labyrinthe::books::mcp::write::report_rules_issue`

| | |
| --- | --- |
| Status | Planned · Phase 3 · Contribute |
| Parent | [`labyrinthe::books::mcp::write`](README.md) |

## Overview

Reports a rules problem or question as an issue, after showing possible duplicates.

## User stories

- As a player who found a contradiction while chatting, I want the assistant to report it, so that it reaches the maintainers.

## Business rules

1. The tool returns duplicates first; creating needs `confirm: true` or naming an existing issue to comment on.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::gateway::issues::report`](../../gateway/issues/report.md): Report an issue
- [`labyrinthe::books::gateway::issues::duplicates`](../../gateway/issues/duplicates.md): Duplicate detection

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
