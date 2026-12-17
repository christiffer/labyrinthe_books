---
fqn: labyrinthe
title: Labyrinthe
status: existing
order: [architecture, books]
uses: []
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Labyrinthe

`labyrinthe`

| | |
| --- | --- |
| Status | Existing |
| Sub-features | [`labyrinthe::architecture`](architecture/README.md)<br>[`labyrinthe::books`](books/README.md) |

## Overview

Everything built for Labyrinthe, as products: the rulebooks, and the product architecture that describes them and anything built next.

## User stories

- As a product owner, I want every Labyrinthe product described the same way, so that I can compare and plan them together.

## Business rules

1. Every product built for Labyrinthe has a place here, with its features under it.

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

This is the product architecture: what the product does and why, in terms its users and its product owner (for the rulebooks, players and the rules committee) would use. It drives the technical design and implementation, and leaves them out: no file formats, tools, commands or code. If you wouldn't discuss it with a non-technical stakeholder, it belongs in the technical docs (`CLAUDE.md`, the folders' READMEs), not here.

Each feature has a page. Its **FQN** (fully qualified name) is its place in the hierarchy, `labyrinthe::<product>::<area>::<feature>…`, in lower-case snake case, and the folders here follow it: a feature with sub-features is a folder with a `README.md`, a leaf is a `.md` file.

Every page has the same sections:

- **Overview**: what it is, in a few sentences.
- **User stories**: who wants it and why.
- **Business rules**: what must always hold.
- **Uses**: features it calls or builds on while it runs.
- **Depends on**: features that must be delivered before it can be.
- **Used by**: the reverse of Uses and Depends on.

A feature does one thing. When a page needs "and also", that is a sub-feature.

Each page starts with a short block of facts: its name, its status, the milestone that plans it (for planned work) and the features it uses and depends on. The header, the links and the feature tree are filled in from those, and checked, so they can't fall out of step; edit the facts and the Overview, User stories and Business rules, not the rest. A user story reads "As a …, I want …, so that ….", and business rules are numbered.

## Feature tree

- [Labyrinthe](README.md) `labyrinthe` (Existing)
  - [Product architecture](architecture/README.md) `labyrinthe::architecture` (Existing)
    - [Feature pages](architecture/feature_pages.md) `labyrinthe::architecture::feature_pages` (Existing)
    - [Feature map](architecture/feature_map.md) `labyrinthe::architecture::feature_map` (Existing)
    - [Milestones](architecture/milestones.md) `labyrinthe::architecture::milestones` (Existing)
    - [Architecture audit](architecture/audit.md) `labyrinthe::architecture::audit` (Existing)
  - [Labyrinthe rulebooks](books/README.md) `labyrinthe::books` (Existing · changes planned in Rules in chat · changes planned in Suggestions · changes planned in Draft rules and review documents)
    - [Rules content](books/content/README.md) `labyrinthe::books::content` (Existing)
      - [Book catalogue](books/content/catalogue/README.md) `labyrinthe::books::content::catalogue` (Existing)
        - [Book groups](books/content/catalogue/groups.md) `labyrinthe::books::content::catalogue::groups` (Existing)
      - [Structured entries](books/content/entries/README.md) `labyrinthe::books::content::entries` (Existing)
        - [Entry order](books/content/entries/order.md) `labyrinthe::books::content::entries::order` (Existing)
        - [Classes](books/content/entries/classes.md) `labyrinthe::books::content::entries::classes` (Existing)
        - [Races](books/content/entries/races.md) `labyrinthe::books::content::entries::races` (Existing)
        - [Powers](books/content/entries/powers.md) `labyrinthe::books::content::entries::powers` (Existing)
        - [Post-8th abilities](books/content/entries/post_8th_abilities.md) `labyrinthe::books::content::entries::post_8th_abilities` (Existing)
        - [Guilds, churches and factions](books/content/entries/guilds.md) `labyrinthe::books::content::entries::guilds` (Existing)
        - [Social statuses](books/content/entries/statuses.md) `labyrinthe::books::content::entries::statuses` (Existing)
        - [Multi-class costs](books/content/entries/cost_tables.md) `labyrinthe::books::content::entries::cost_tables` (Existing)
      - [Plain-text writing](books/content/writing.md) `labyrinthe::books::content::writing` (Existing)
      - [Content validation](books/content/validation.md) `labyrinthe::books::content::validation` (Existing)
      - [Cross-references](books/content/cross_references/README.md) `labyrinthe::books::content::cross_references` (Existing · changes planned in Rules in chat)
        - [References in print](books/content/cross_references/in_print.md) `labyrinthe::books::content::cross_references::in_print` (Existing)
        - [References on the site](books/content/cross_references/on_the_site.md) `labyrinthe::books::content::cross_references::on_the_site` (Existing)
        - [References in chat](books/content/cross_references/in_chat.md) `labyrinthe::books::content::cross_references::in_chat` (Planned · Rules in chat)
      - [Shared content](books/content/shared_content.md) `labyrinthe::books::content::shared_content` (Existing)
      - [Glossary](books/content/glossary.md) `labyrinthe::books::content::glossary` (Existing · changes planned in Rules in chat)
    - [Presentation](books/presentation/README.md) `labyrinthe::books::presentation` (Existing)
      - [House style](books/presentation/house_style.md) `labyrinthe::books::presentation::house_style` (Existing)
      - [Entry layouts](books/presentation/entry_layouts.md) `labyrinthe::books::presentation::entry_layouts` (Existing)
    - [Printed books](books/print/README.md) `labyrinthe::books::print` (Existing)
      - [Cover](books/print/cover.md) `labyrinthe::books::print::cover` (Existing)
      - [Index](books/print/index.md) `labyrinthe::books::print::index` (Existing)
    - [Web site](books/site/README.md) `labyrinthe::books::site` (Existing · changes planned in Rules in chat · changes planned in Suggestions · changes planned in One site)
      - [Navigation](books/site/navigation.md) `labyrinthe::books::site::navigation` (Existing)
      - [Search](books/site/search.md) `labyrinthe::books::site::search` (Existing)
      - [Speed](books/site/speed.md) `labyrinthe::books::site::speed` (Existing)
      - [Signed in across the site](books/site/signed_in.md) `labyrinthe::books::site::signed_in` (Planned · One site)
      - [Earlier editions](books/site/editions.md) `labyrinthe::books::site::editions` (Planned · One site)
    - [Rules in chat](books/chat/README.md) `labyrinthe::books::chat` (Planned · Rules in chat · changes planned in Suggestions)
      - [Connecting an assistant](books/chat/connecting.md) `labyrinthe::books::chat::connecting` (Planned · Rules in chat · changes planned in Suggestions)
      - [Finding rules](books/chat/finding.md) `labyrinthe::books::chat::finding` (Planned · Rules in chat)
      - [Reading an entry](books/chat/reading.md) `labyrinthe::books::chat::reading` (Planned · Rules in chat)
      - [Browsing the books](books/chat/browsing.md) `labyrinthe::books::chat::browsing` (Planned · Rules in chat)
      - [Released rules](books/chat/editions.md) `labyrinthe::books::chat::editions` (Planned · Rules in chat)
      - [Citations](books/chat/citations.md) `labyrinthe::books::chat::citations` (Planned · Rules in chat)
      - [Fair use](books/chat/fair_use.md) `labyrinthe::books::chat::fair_use` (Planned · Rules in chat)
      - [Availability](books/chat/availability.md) `labyrinthe::books::chat::availability` (Planned · Rules in chat · changes planned in One site)
      - [Up to date](books/chat/freshness.md) `labyrinthe::books::chat::freshness` (Planned · Rules in chat)
    - [Change review](books/review/README.md) `labyrinthe::books::review` (Existing · changes planned in Draft rules and review documents)
      - [Automatic checks](books/review/checks.md) `labyrinthe::books::review::checks` (Existing)
      - [Highlighted changes](books/review/highlighted_changes.md) `labyrinthe::books::review::highlighted_changes` (Existing)
      - [Preview](books/review/preview.md) `labyrinthe::books::review::preview` (Existing)
      - [Review documents](books/review/documents/README.md) `labyrinthe::books::review::documents` (Planned · Draft rules and review documents)
        - [One-page summary](books/review/documents/one_page.md) `labyrinthe::books::review::documents::one_page` (Planned · Draft rules and review documents)
        - [Collated draft](books/review/documents/collated.md) `labyrinthe::books::review::documents::collated` (Planned · Draft rules and review documents)
    - [Suggestions](books/suggestions/README.md) `labyrinthe::books::suggestions` (Planned · Suggestions)
      - [Contributor accounts](books/suggestions/accounts/README.md) `labyrinthe::books::suggestions::accounts` (Planned · Suggestions)
        - [Signing in](books/suggestions/accounts/sign_in.md) `labyrinthe::books::suggestions::accounts::sign_in` (Planned · Suggestions)
        - [Contribution terms](books/suggestions/accounts/contribution_terms.md) `labyrinthe::books::suggestions::accounts::contribution_terms` (Planned · Suggestions)
        - [Credit](books/suggestions/accounts/credit.md) `labyrinthe::books::suggestions::accounts::credit` (Planned · Suggestions)
        - [Privacy](books/suggestions/accounts/privacy.md) `labyrinthe::books::suggestions::accounts::privacy` (Planned · Suggestions)
        - [Suspension](books/suggestions/accounts/suspension.md) `labyrinthe::books::suggestions::accounts::suspension` (Planned · Suggestions)
      - [What can be changed](books/suggestions/what_can_be_changed.md) `labyrinthe::books::suggestions::what_can_be_changed` (Planned · Suggestions)
      - [Checks before sending](books/suggestions/before_sending.md) `labyrinthe::books::suggestions::before_sending` (Planned · Suggestions)
      - [Suggesting in chat](books/suggestions/in_chat.md) `labyrinthe::books::suggestions::in_chat` (Planned · Suggestions)
      - [Suggesting on the site](books/suggestions/on_the_site.md) `labyrinthe::books::suggestions::on_the_site` (Planned · Suggestions · changes planned in One site)
      - [Reporting a problem](books/suggestions/reporting_problems.md) `labyrinthe::books::suggestions::reporting_problems` (Planned · Suggestions)
      - [Filing for the committee](books/suggestions/filing.md) `labyrinthe::books::suggestions::filing` (Planned · Suggestions · changes planned in Draft rules and review documents)
      - [Limits](books/suggestions/limits.md) `labyrinthe::books::suggestions::limits` (Planned · Suggestions)
    - [Draft rules](books/draft_rules/README.md) `labyrinthe::books::draft_rules` (Planned · Draft rules and review documents)
      - [Drafting a rule](books/draft_rules/drafting.md) `labyrinthe::books::draft_rules::drafting` (Planned · Draft rules and review documents)
      - [Status and approval](books/draft_rules/approval.md) `labyrinthe::books::draft_rules::approval` (Planned · Draft rules and review documents)
      - [Integrating an approved rule](books/draft_rules/integration.md) `labyrinthe::books::draft_rules::integration` (Planned · Draft rules and review documents)
    - [Releases](books/releases/README.md) `labyrinthe::books::releases` (Existing · changes planned in Rules in chat)
      - [Release notes](books/releases/release_notes.md) `labyrinthe::books::releases::release_notes` (Existing · changes planned in Suggestions)
    - [Rulebook conversion](books/conversion/README.md) `labyrinthe::books::conversion` (Existing)
      - [Starting a book](books/conversion/new_book.md) `labyrinthe::books::conversion::new_book` (Existing)
      - [Transcription](books/conversion/transcription.md) `labyrinthe::books::conversion::transcription` (Existing)
      - [Proofreading](books/conversion/proofreading.md) `labyrinthe::books::conversion::proofreading` (Existing)
