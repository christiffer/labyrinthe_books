# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This repository contains Typst source files for the Labyrinthe live role-playing game rulebooks. Each book is a folder under `books/`, and they all share `books/lib/`.

## Build Commands

The toolchain (pinned typst, pre-commit, Liberation fonts, poppler) is managed by Devbox (`devbox.json`). Always build through it so system fonts don't leak into the PDF:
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
    assets/labyrinthe.jpeg
  <book>/
    main.typ               metadata (#show: book.with(...)) + ordered chapter includes
    chapters/*.typ         prose chapters; they load data from ../data/
    data/<kind>/*.json     data rendered by components (one file per entry)
    data/<kind>/_order.yaml  optional: explicit order for that folder (must list every file)
    data/_files.yaml       GENERATED list of each folder's files in book order (scripts/generate.sh)
    assets/                cover art etc.
```

### Paths
- Import the shared lib with root-relative paths: `#import "/books/lib/components.typ": class-entry`.
- Inside a book, use relative paths: `json("../data/costs/any.json")`, `image("assets/cover.jpeg")`.
- Pass the cover to `book()` as content (`image(...)`), not as a path string, so its path resolves relative to the book.

### Auto-included data folders
Typst can't list directories, so `scripts/generate.sh` writes `books/<book>/data/_files.yaml`. It maps every data folder (`"costs"`, `"races/elves"`, …) to its files as root-relative paths, in natural-sort order (`table_2` before `table_10`) or in the order of the folder's `_order.yaml`. Chapters read it with `yaml("../data/_files.yaml")` and the helpers in `books/lib/data.typ`:
- `each-file(files, folder, render, separator: ..)` renders every file in a folder, e.g. `#each-file(yaml("../data/_files.yaml"), "multiclass_options", class-entry, separator: pagebreak())`.
- `data-files(files, folder)` returns the paths, and `load-data(path)` loads JSON or YAML.

So adding a class means adding a file to `data/multiclass_options/` and running `devbox run generate`. The pre-commit hook and CI catch a stale `_files.yaml`, and `_order.yaml` must name every file, so a stray file fails loudly.

### Shared lib
- `book(title:, cover:, version:, date:)`: a show-rule template. It sets up the page, text, cover page, heading styles and table of contents. `version` and `date` default to `sys.inputs`.
- `book-index()`: the Index chapter. Each book places it where it wants.
- `components.typ`:
  - `ability-table(data, n)`: an ability table (`[{index, available, desc, cost}]`). It adds index entries.
  - `class-entry(data)`: a full class: title, description, levels or `versions`, `notes`, `post_6th`.
  - `level-table(levels)`: a level-progression table (`{"1": {description, life?}}`).
  - `cost-table(data)`: a multi-class cost table (`{title, options: [{class, costs, notes}]}`).

### Dependencies
`@preview/in-dexter:0.7.2` for the index. Import it only through `books/lib/index.typ`.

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
- JSON validation and formatting
- Trailing whitespace removal
- End-of-file fixing
- `scripts/generate.sh` regenerates `books/*/data/_files.yaml` (commit the result)

Run manually with: `pre-commit run --all-files`
