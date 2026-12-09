# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This repository contains Typst source files for Labyrinthe live role-playing game rulebooks. Each book is a self-contained Typst document in the `typst/` directory.

## Build Commands

The toolchain (pinned typst, pre-commit, Liberation fonts) is managed by Devbox (`devbox.json`). Always build through it so system fonts don't leak into the PDF:
```sh
devbox run build              # all books -> build/<book>.pdf
devbox run build classes      # one book (classes | races)
devbox run watch classes      # rebuild on change
devbox run check              # pre-commit on all files + build everything, STRICT=1 (warnings fail)
devbox run compare [ref]      # page-by-page diff of rendered PDFs vs ref (default origin/main)
VERSION=1.0.0 DATE="Jan 2027" devbox run build   # override the cover edition and date
```
`scripts/build.sh` does the actual work. It treats any top-level `typst/*.typ` file that calls `#document(` as a book. `scripts/compare.sh` builds a base ref in a temporary worktree and compares rendered pages. Use it to confirm that a restructuring change renders identically ("No rendered changes").

CI: `.github/workflows/check.yml` runs `devbox run check` on PRs and on pushes to main, plus `compare` against the base branch on PRs (shown in the job summary). `release.yml` publishes a GitHub release with every book attached when a `v*` tag is pushed.

## Architecture

### Book Entry Points
Each book has a root `.typ` file in `typst/`:
- `typst/classes.typ` - Evolution (Classes) rulebook
- `typst/races.typ` - Evolution (Races) rulebook

These import the shared `doc.typ` template and include chapter files from their respective subdirectories.

### Shared Components
- `typst/doc.typ` - Document template (page layout, headers, footers, heading styles)
- `typst/functions.typ` - Reusable functions for rendering content:
  - `json_to_table()` - Renders ability tables from JSON
  - `json_to_class()` - Renders complete class definitions from JSON
  - `class_table()` - Renders class level progression tables
  - `table_of_costs()` - Renders cost comparison tables
- `typst/version.typ` - Version/date handling via `sys.inputs`

### Data-Driven Content
Class and ability data is stored in JSON files and rendered programmatically:
- `typst/classes/classes/*.json` - Individual class definitions
- `typst/classes/tables/*.json` - Ability tables
- `typst/classes/costs/*.json` - Class cost tables

JSON structure for classes includes `title`, `description`, `levels` (keyed by level number), optional `versions` for class variants, optional `notes`, and optional `post_6th` abilities.

### Dependencies
Uses the `in-dexter` package (`@preview/in-dexter:0.7.2`) for index generation.

## Typst Conventions

- Keep content and styling separate; styles are defined in `doc.typ`
- Use JSON data files for repetitive content like class abilities
- Encapsulate reusable layouts in functions (see `functions.typ`)
- Use labels and references (`<label>`, `@label`) for cross-references

## Directory Structure Note

- `old_srcs/` - Legacy rulebook sources being converted from; do not edit

## Task Tracking

Tasks live in GitHub Issues (`gh issue list`, `gh issue view <n>`). Issue #15 tracks the framework revival and lists the phases in order.

- Framework work (layout, data format, auto-generated chapters, CI) uses the content **as it is**. Restructuring PRs should produce page-identical PDFs.
- Rules-content problems (typos, wording, suspect values, `TO DO`s) go in the content-pass issue (#14). Don't fix them in framework PRs.
- Some data files were hallucinated by an old version of Copilot. Treat data files that no chapter references as suspect, and ask before including them.

## Pre-commit Hooks

Pre-commit hooks run automatically on commit:
- JSON validation and formatting
- Trailing whitespace removal
- End-of-file fixing

Run manually with: `pre-commit run --all-files`
