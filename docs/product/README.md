# Labyrinthe rulebooks

`labyrinthe::books`

| | |
| --- | --- |
| Status | Existing |
| Sub-features | [`labyrinthe::books::content`](content/README.md)<br>[`labyrinthe::books::layout`](layout/README.md)<br>[`labyrinthe::books::build`](build/README.md)<br>[`labyrinthe::books::site`](site/README.md)<br>[`labyrinthe::books::ci`](ci/README.md)<br>[`labyrinthe::books::conversion`](conversion/README.md) |

## Overview

The Labyrinthe rulebooks as one product: the Typst sources in this repository, and the PDFs and web site built from them.

## User stories

- As a Labyrinthe player, I want the current rules in a form I can read and search, so that I can play by them.
- As a member of the rules committee, I want every change to arrive as a reviewable pull request with a rendered preview, so that nothing changes the rules without review.

## Business rules

1. The repository on GitHub is the single source of truth: every change is a pull request against `main`.
2. The rules committee reviews and merges, on GitHub.
3. Rules content stays © The Labyrinthe Club Ltd.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

None.

## How to read these pages

Each feature has a page. Its **FQN** (fully qualified name) is its place in the hierarchy, `labyrinthe::books::<area>::<feature>::<sub-feature>`, in lower-case snake case, and the folders here follow it: a feature with sub-features is a folder with a `README.md`, a leaf is a `.md` file.

Every page has the same sections:

- **Overview**: what it is, in a few sentences.
- **User stories**: who wants it and why.
- **Business rules**: what must always hold.
- **Uses**: features it calls or builds on while it runs.
- **Depends on**: features that must be delivered before it can be.
- **Used by**: the reverse of Uses and Depends on. Keep it in step when you change either.

A feature does one thing. When a page needs "and also", that is a sub-feature.


## Feature tree

- [Labyrinthe rulebooks](README.md) `labyrinthe::books` (Existing)
  - [Rules content](content/README.md) `labyrinthe::books::content` (Existing)
    - [Book definition](content/books.md) `labyrinthe::books::content::books` (Existing)
    - [Data files](content/data_files.md) `labyrinthe::books::content::data_files` (Existing)
    - [Markdown prose](content/prose.md) `labyrinthe::books::content::prose` (Existing)
    - [Schemas](content/schemas.md) `labyrinthe::books::content::schemas` (Existing)
    - [References](content/references.md) `labyrinthe::books::content::references` (Existing)
    - [Shared content](content/shared_content.md) `labyrinthe::books::content::shared_content` (Existing)
    - [Glossary](content/glossary.md) `labyrinthe::books::content::glossary` (Existing)
  - [Layout](layout/README.md) `labyrinthe::books::layout` (Existing)
    - [Theme](layout/theme.md) `labyrinthe::books::layout::theme` (Existing)
    - [Components](layout/components.md) `labyrinthe::books::layout::components` (Existing)
  - [Build](build/README.md) `labyrinthe::books::build` (Existing)
    - [Toolchain](build/toolchain.md) `labyrinthe::books::build::toolchain` (Existing)
    - [PDF build](build/pdf.md) `labyrinthe::books::build::pdf` (Existing)
    - [Cover](build/cover.md) `labyrinthe::books::build::cover` (Existing)
    - [Book index](build/book_index.md) `labyrinthe::books::build::book_index` (Existing)
    - [Changes PDF](build/changes_pdf.md) `labyrinthe::books::build::changes_pdf` (Existing)
  - [Web site](site/README.md) `labyrinthe::books::site` (Existing)
    - [Site pages](site/pages.md) `labyrinthe::books::site::pages` (Existing)
    - [Site search](site/search.md) `labyrinthe::books::site::search` (Existing)
    - [Page weight](site/page_weight.md) `labyrinthe::books::site::page_weight` (Existing)
  - [Continuous integration](ci/README.md) `labyrinthe::books::ci` (Existing)
    - [Pre-commit hooks](ci/pre_commit.md) `labyrinthe::books::ci::pre_commit` (Existing)
    - [Check](ci/check.md) `labyrinthe::books::ci::check` (Existing)
    - [Compare](ci/compare.md) `labyrinthe::books::ci::compare` (Existing)
    - [Labels](ci/labels.md) `labyrinthe::books::ci::labels` (Existing)
    - [Release](ci/release.md) `labyrinthe::books::ci::release` (Existing)
  - [Rulebook conversion](conversion/README.md) `labyrinthe::books::conversion` (Existing)
    - [New book](conversion/new_book.md) `labyrinthe::books::conversion::new_book` (Existing)
    - [Source text](conversion/source_text.md) `labyrinthe::books::conversion::source_text` (Existing)
    - [Proof](conversion/proof.md) `labyrinthe::books::conversion::proof` (Existing)
