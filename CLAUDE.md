# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This repository contains Typst source files for the Labyrinthe live role-playing game rulebooks. Each book is a folder under `books/`, and they all share `books/lib/`.

## Build Commands

The toolchain (pinned typst, pre-commit, Liberation fonts, poppler, yq, typstyle, yamlfmt, check-jsonschema) is managed by Devbox (`devbox.json`). Always build through it so system fonts don't leak into the PDF:
```sh
devbox run build                       # all books -> build/<book>.pdf
devbox run build evolution-classes     # one book (the folder name under books/)
devbox run watch evolution-classes     # rebuild on change
devbox run check                       # pre-commit on all files + build everything, STRICT=1 (warnings fail)
devbox run compare [ref]               # page-by-page diff of rendered PDFs vs ref (default origin/main)
devbox run generate                    # regenerate books/*/data/_files.yaml after adding/removing/renaming data files
VERSION=1.0.0 DATE="Jan 2027" devbox run build   # override the cover edition and date
```
`scripts/build.sh` does the actual work. Every `books/<book>/main.typ` is a book, and Typst runs with the repository root as `--root`.

`scripts/compare.sh` builds a base ref in a temporary worktree and compares rendered pages. Use it to confirm that a restructuring change renders identically ("No rendered changes"). If you renamed a book, set `RENAMED="old=new …"` so the old and new PDFs are paired up.

CI: `.github/workflows/check.yml` runs `devbox run check` on PRs and on pushes to main, plus `compare` against the base branch on PRs. The result is posted as a single PR comment (marker `<!-- pdf-compare -->`) that is updated on each push. `release.yml` publishes a GitHub release with every book attached (`<book>-<version>.pdf`). Versions are CalVer `vYY.MM.N` (N = release within the month). Run the workflow on main (`gh workflow run release.yml`) to tag the next version automatically (`scripts/next-version.sh`), or push a `vYY.MM.N` tag by hand.

## Architecture

```
books/
  lib/                     shared by every book
    book.typ               book() template + book-index()
    components.typ         rendering components for data files
    index.typ              pins the in-dexter version; re-exports index, make-index
    markdown.typ           pins the cmarker version; prose() renders Markdown fields
    schemas/*.schema.json  JSON Schema per data type (class, ability/cost/level table)
    assets/labyrinthe.jpeg
  <book>/
    main.typ               metadata (#show: book.with(...)) + ordered chapter includes
    chapters/*.typ         prose chapters; they load data from ../data/
    data/<kind>/*.yaml     data rendered by components (one file per entry)
    data/<kind>/_order.yaml  optional: explicit order for that folder (must list every file)
    data/_files.yaml       GENERATED list of each folder's files in book order (scripts/generate.sh)
    assets/                cover art etc.
```

### Paths
- Import the shared lib with root-relative paths: `#import "/books/lib/components.typ": class-entry`.
- Inside a book, use relative paths: `yaml("../data/costs/any.yaml")`, `image("assets/cover.jpeg")`.
- Pass the cover to `book()` as content (`image(...)`), not as a path string, so its path resolves relative to the book.

### Auto-included data folders
Typst can't list directories, so `scripts/generate.sh` writes `books/<book>/data/_files.yaml`. It maps every data folder (`"costs"`, `"races/elves"`, …) to its files as root-relative paths, in natural-sort order (`table_2` before `table_10`) or in the order of the folder's `_order.yaml`. Chapters read it with `yaml("../data/_files.yaml")` and the helpers in `books/lib/data.typ`:
- `each-file(files, folder, render, separator: ..)` renders every file in a folder, e.g. `#each-file(yaml("../data/_files.yaml"), "multiclass_options", class-entry, separator: pagebreak())`.
- `data-files(files, folder)` returns the paths, and `load-data(path)` loads JSON or YAML.

So adding a class means adding a file to `data/multiclass_options/` and running `devbox run generate`. The pre-commit hook and CI catch a stale `_files.yaml`, and `_order.yaml` must name every file, so a stray file fails loudly.

### Data files
- YAML, one file per entry. Prose fields (descriptions, notes, ability text) are **Markdown**, rendered with `prose()` from `books/lib/markdown.typ` (cmarker with smart quotes and raw Typst off). Write long prose as `|-` block scalars. A single newline is a soft break, so end a line with `\` for a line break, and leave a blank line for a new paragraph. Escape a line that starts with `+ `, `- `, `* `, `#` or `1. ` (`\+ 1 NAC`), or Markdown makes it a list or heading.
- Values that aren't prose are structured fields: `cost` (an integer, or a string for notation like `"40*"`, `"+50"`, `"30/10"`), `table`, `max`, `life`, `index`.
- Levels are lists: `levels: [{level: 1, life: "30/10", description: …}]`. Cost-table `costs` are a list of the level 1, 2, … costs.
- Each file's first line declares its schema, for editors (yaml-language-server) and for `scripts/check-schemas.sh` (pre-commit and CI): `# yaml-language-server: $schema=../../../lib/schemas/class.schema.json`. Copy it into new files; a file without one isn't validated. Most races data has no schema yet (#8).

### Shared lib
- `book(title:, cover:, version:, date:)`: a show-rule template. It sets up the page, text, cover page, heading styles and table of contents. `version` and `date` default to `sys.inputs`.
- `book-index()`: the Index chapter. Each book places it where it wants.
- `components.typ`:
  - `ability-table(data, n)`: an ability table (`[{index, available, cost, description}]`). It adds index entries.
  - `class-entry(data)`: a full class: title, description, levels or `versions`, `notes`, `post_6th`.
  - `level-table(levels)`: a level-progression table (`[{level, life?, description?}]`).
  - `cost-table(data)`: a multi-class cost table (`{title, options: [{class, costs, notes?}]}`).

### Dependencies
`@preview/in-dexter:0.7.2` for the index. Import it only through `books/lib/index.typ`.
`@preview/cmarker:0.1.10` for Markdown prose. Import it only through `books/lib/markdown.typ`.

## Typst Conventions

- Keep content and styling separate. Styles live in `books/lib/book.typ`.
- Use data files for repetitive content like class abilities.
- Encapsulate reusable layouts in `books/lib/components.typ` (kebab-case names).
- Use labels and references (`<label>`, `@label`) for cross-references.

## Directory Structure Note

- `old_srcs/` - Legacy rulebook sources being converted from; do not edit

## Task Tracking

Tasks live in GitHub Issues (`gh issue list`, `gh issue view <n>`). Issue #15 tracks the framework revival and lists the phases in order.

- Framework work (layout, data format, auto-generated chapters, CI) uses the content **as it is**. Restructuring PRs should produce page-identical PDFs.
- Rules-content problems (typos, wording, suspect values, `TO DO`s) go in the content-pass issue (#14). Don't fix them in framework PRs.
- Some data files were hallucinated by an old version of Copilot. Treat data files that no chapter references as suspect, and ask before including them.

## Pre-commit Hooks

Pre-commit hooks run automatically on commit:
- YAML validation and formatting (`yamlfmt`, which keeps key order; config in `.yamlfmt.yaml`)
- Schema validation of data files (`scripts/check-schemas.sh`)
- Typst formatting (`typstyle`)
- JSON validation and formatting (schemas and tool settings)
- Trailing whitespace removal
- End-of-file fixing
- `scripts/generate.sh` regenerates `books/*/data/_files.yaml` (commit the result)

The local hooks run the devbox-pinned tools through `scripts/tool.sh`, which falls back to `devbox run` outside the devbox shell.

Run manually with: `pre-commit run --all-files`
