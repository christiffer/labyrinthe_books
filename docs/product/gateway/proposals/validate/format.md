# Format check

`labyrinthe::books::gateway::proposals::validate::format`

| | |
| --- | --- |
| Status | Planned · Phase 3 · Contribute |
| Parent | [`labyrinthe::books::gateway::proposals::validate`](README.md) |

## Overview

The changed files are run through the repository's formatters (yamlfmt, end-of-file and whitespace fixes), and the formatted result is what gets committed.

## User stories

- As a member of the rules committee, I want suggestion PRs to pass pre-commit, so that I never fix whitespace by hand.

## Business rules

1. Formatting may change only the edited unit; a formatter change elsewhere in the file is an error (it means `main` itself isn't formatted).
2. YAML quoting is the gateway's job: a contributor never writes YAML, only text.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::build::toolchain`](../../../build/toolchain.md): Toolchain

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.
