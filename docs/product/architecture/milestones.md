---
fqn: labyrinthe::architecture::milestones
title: Milestones
status: existing
milestones:
  - id: rules_in_chat
    title: Rules in chat
    summary: Players ask their chat assistant about the rules, and it answers from the books themselves, quoting and linking them.
  - id: suggestions
    title: Suggestions
    summary: Anyone suggests a change to the wording of the rules, from chat or from the site, without learning the tools the rules committee uses; each suggestion becomes a proposal for the committee to review.
  - id: word
    title: Suggesting in Word
    summary: Contributors download a book as a Word document, make their changes with Track Changes, and upload it; the tracked changes become one suggestion.
uses:
  - labyrinthe::architecture::feature_pages
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Milestones

`labyrinthe::architecture::milestones`

| | |
| --- | --- |
| Status | Existing |
| Parent | [`labyrinthe::architecture`](README.md) |

## Overview

Work that is agreed but not built yet is described before it is built, in the same way as what exists, and grouped into milestones delivered in order. A planned feature names its milestone. A milestone that changes a feature which already exists, or comes in an earlier milestone, marks the rules it changes on that feature's page. This page lists the milestones, each with the features it adds and the features it changes.

## User stories

- As a product owner, I want planned work described before it is built, so that we agree on what it must do first.
- As a contributor, I want to see what is coming and in what order, so that I build each piece on what is already there.
- As a reader of the architecture, I want to tell what exists from what is planned, so that I don't rely on a feature that isn't there yet.

## Business rules

1. Each planned feature belongs to one milestone, and milestones are delivered in the order listed here.
2. A feature relies only on features that exist or are planned in its own or an earlier milestone. A feature that a later milestone changes may rely on that milestone's features, for that change.
3. A milestone's change to a feature that already exists, or comes in an earlier milestone, is written as business rules marked "Planned in" and the milestone's name, and the feature lists the milestone.
4. A planned feature goes where it belongs in the hierarchy, under an existing feature when that is its home.
5. When a milestone is delivered, its features become existing and its marks are removed, in the same proposal.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::architecture::feature_pages`](feature_pages.md): Feature pages

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::architecture::audit`](audit.md): Architecture audit

## Milestones

In delivery order, with the features each one adds and the features it changes.

### Rules in chat

Players ask their chat assistant about the rules, and it answers from the books themselves, quoting and linking them.

Adds:

- [`labyrinthe::books::content::cross_references::in_chat`](../books/content/cross_references/in_chat.md): References in chat (planned: Rules in chat)
- [`labyrinthe::books::chat`](../books/chat/README.md): Rules in chat (planned: Rules in chat)
- [`labyrinthe::books::chat::connecting`](../books/chat/connecting.md): Connecting an assistant (planned: Rules in chat)
- [`labyrinthe::books::chat::finding`](../books/chat/finding.md): Finding rules (planned: Rules in chat)
- [`labyrinthe::books::chat::reading`](../books/chat/reading.md): Reading an entry (planned: Rules in chat)
- [`labyrinthe::books::chat::browsing`](../books/chat/browsing.md): Browsing the books (planned: Rules in chat)
- [`labyrinthe::books::chat::editions`](../books/chat/editions.md): Released and upcoming rules (planned: Rules in chat)
- [`labyrinthe::books::chat::citations`](../books/chat/citations.md): Citations (planned: Rules in chat)
- [`labyrinthe::books::chat::fair_use`](../books/chat/fair_use.md): Fair use (planned: Rules in chat)
- [`labyrinthe::books::chat::availability`](../books/chat/availability.md): Availability (planned: Rules in chat)
- [`labyrinthe::books::chat::freshness`](../books/chat/freshness.md): Up to date (planned: Rules in chat)

Changes:

- [`labyrinthe::books`](../books/README.md): Labyrinthe rulebooks
- [`labyrinthe::books::content::cross_references`](../books/content/cross_references/README.md): Cross-references
- [`labyrinthe::books::content::glossary`](../books/content/glossary.md): Glossary
- [`labyrinthe::books::site`](../books/site/README.md): Web site
- [`labyrinthe::books::releases`](../books/releases/README.md): Releases

### Suggestions

Anyone suggests a change to the wording of the rules, from chat or from the site, without learning the tools the rules committee uses; each suggestion becomes a proposal for the committee to review.

Adds:

- [`labyrinthe::books::suggestions`](../books/suggestions/README.md): Suggestions (planned: Suggestions)
- [`labyrinthe::books::suggestions::accounts`](../books/suggestions/accounts/README.md): Contributor accounts (planned: Suggestions)
- [`labyrinthe::books::suggestions::accounts::sign_in`](../books/suggestions/accounts/sign_in.md): Signing in (planned: Suggestions)
- [`labyrinthe::books::suggestions::accounts::contribution_terms`](../books/suggestions/accounts/contribution_terms.md): Contribution terms (planned: Suggestions)
- [`labyrinthe::books::suggestions::accounts::credit`](../books/suggestions/accounts/credit.md): Credit (planned: Suggestions)
- [`labyrinthe::books::suggestions::accounts::privacy`](../books/suggestions/accounts/privacy.md): Privacy (planned: Suggestions)
- [`labyrinthe::books::suggestions::accounts::suspension`](../books/suggestions/accounts/suspension.md): Suspension (planned: Suggestions)
- [`labyrinthe::books::suggestions::what_can_be_changed`](../books/suggestions/what_can_be_changed.md): What can be changed (planned: Suggestions)
- [`labyrinthe::books::suggestions::before_sending`](../books/suggestions/before_sending.md): Checks before sending (planned: Suggestions)
- [`labyrinthe::books::suggestions::in_chat`](../books/suggestions/in_chat.md): Suggesting in chat (planned: Suggestions)
- [`labyrinthe::books::suggestions::on_the_site`](../books/suggestions/on_the_site.md): Suggesting on the site (planned: Suggestions)
- [`labyrinthe::books::suggestions::reporting_problems`](../books/suggestions/reporting_problems.md): Reporting a problem (planned: Suggestions)
- [`labyrinthe::books::suggestions::becoming_a_proposal`](../books/suggestions/becoming_a_proposal.md): Becoming a proposal (planned: Suggestions)
- [`labyrinthe::books::suggestions::limits`](../books/suggestions/limits.md): Limits (planned: Suggestions)

Changes:

- [`labyrinthe::books`](../books/README.md): Labyrinthe rulebooks
- [`labyrinthe::books::site`](../books/site/README.md): Web site
- [`labyrinthe::books::chat::connecting`](../books/chat/connecting.md): Connecting an assistant
- [`labyrinthe::books::review::preview`](../books/review/preview.md): Preview
- [`labyrinthe::books::releases::release_notes`](../books/releases/release_notes.md): Release notes

### Suggesting in Word

Contributors download a book as a Word document, make their changes with Track Changes, and upload it; the tracked changes become one suggestion.

Adds:

- [`labyrinthe::books::suggestions::in_word`](../books/suggestions/in_word/README.md): Suggesting in Word (planned: Suggesting in Word)
- [`labyrinthe::books::suggestions::in_word::download`](../books/suggestions/in_word/download.md): Downloading a book (planned: Suggesting in Word)
- [`labyrinthe::books::suggestions::in_word::uploading`](../books/suggestions/in_word/uploading.md): Uploading changes (planned: Suggesting in Word)
- [`labyrinthe::books::suggestions::in_word::tracked_changes`](../books/suggestions/in_word/tracked_changes.md): Tracked changes (planned: Suggesting in Word)
- [`labyrinthe::books::suggestions::in_word::comments`](../books/suggestions/in_word/comments.md): Comments (planned: Suggesting in Word)
- [`labyrinthe::books::suggestions::in_word::import_report`](../books/suggestions/in_word/import_report.md): Upload report (planned: Suggesting in Word)

Changes:

- [`labyrinthe::books::site::navigation`](../books/site/navigation.md): Navigation
- [`labyrinthe::books::suggestions`](../books/suggestions/README.md): Suggestions
- [`labyrinthe::books::suggestions::limits`](../books/suggestions/limits.md): Limits
