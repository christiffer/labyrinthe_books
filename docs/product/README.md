# Labyrinthe rulebooks

`labyrinthe::books`

| | |
| --- | --- |
| Status | Existing |
| Sub-features | [`labyrinthe::books::content`](content/README.md)<br>[`labyrinthe::books::build`](build/README.md)<br>[`labyrinthe::books::site`](site/README.md)<br>[`labyrinthe::books::ci`](ci/README.md) |

## Overview

The Labyrinthe rulebooks as one product: the Typst sources in this repository, and the PDFs and web site built from them. Planned features add ways to read and change the rules without GitHub, Typst or Claude Code.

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
- **Business rules**: what must always hold. Numbers in them (limits, retention) are defaults to confirm.
- **Uses**: features it calls or builds on while it runs.
- **Depends on**: features that must be delivered before it can be.
- **Used by**: the reverse of Uses and Depends on. Keep it in step when you change either.

A feature does one thing. When a page needs "and also", that is a sub-feature. **Status** is `Existing` (built) or `Planned` with the milestone that delivers it.

## Roadmap

Planned work comes in milestones, each building on the one before:

| Milestone | Delivers |
| --- | --- |
| Read MCP | A public MCP server for reading, searching and asking about the rules, on a gateway in the homelab cluster, over an index of the books. |
| Suggestions | Anyone signs in with Google and suggests a change (from chat or from the site) or reports a problem; each suggestion becomes a pull request with a public preview, which the committee fixes up, merges or closes. |
| Word round trip | Download a chapter as Word, edit with Track Changes, upload: the tracked changes become a suggestion. |


## Feature tree

- [Labyrinthe rulebooks](README.md) `labyrinthe::books` (Existing)
  - [Rules content](content/README.md) `labyrinthe::books::content` (Existing)
    - [Data files](content/data_files.md) `labyrinthe::books::content::data_files` (Existing)
    - [Schemas](content/schemas.md) `labyrinthe::books::content::schemas` (Existing)
    - [References](content/references.md) `labyrinthe::books::content::references` (Existing)
    - [Shared content](content/shared_content.md) `labyrinthe::books::content::shared_content` (Existing)
    - [Glossary](content/glossary.md) `labyrinthe::books::content::glossary` (Existing)
  - [Build](build/README.md) `labyrinthe::books::build` (Existing)
    - [Toolchain](build/toolchain.md) `labyrinthe::books::build::toolchain` (Existing)
    - [PDF build](build/pdf.md) `labyrinthe::books::build::pdf` (Existing)
    - [Changes PDF](build/changes_pdf.md) `labyrinthe::books::build::changes_pdf` (Existing)
  - [Web site](site/README.md) `labyrinthe::books::site` (Existing)
    - [Site pages](site/pages.md) `labyrinthe::books::site::pages` (Existing)
    - [Site search](site/search.md) `labyrinthe::books::site::search` (Existing)
  - [Continuous integration](ci/README.md) `labyrinthe::books::ci` (Existing)
    - [Check](ci/check.md) `labyrinthe::books::ci::check` (Existing)
    - [Compare](ci/compare.md) `labyrinthe::books::ci::compare` (Existing)
    - [Labels](ci/labels.md) `labyrinthe::books::ci::labels` (Existing)
    - [Release](ci/release.md) `labyrinthe::books::ci::release` (Existing)
