# Labyrinthe rulebooks

`labyrinthe::books`

| | |
| --- | --- |
| Status | Existing |
| Sub-features | [`labyrinthe::books::content`](content/README.md)<br>[`labyrinthe::books::build`](build/README.md)<br>[`labyrinthe::books::site`](site/README.md)<br>[`labyrinthe::books::ci`](ci/README.md)<br>[`labyrinthe::books::platform`](platform/README.md)<br>[`labyrinthe::books::identity`](identity/README.md)<br>[`labyrinthe::books::gateway`](gateway/README.md)<br>[`labyrinthe::books::mcp`](mcp/README.md)<br>[`labyrinthe::books::word`](word/README.md) |

## Overview

The Labyrinthe rulebooks as one product: the Typst sources in this repository, the PDFs and web site built from them, and the services that let people read and change the rules without using GitHub, Typst or Claude Code.

## User stories

- As a Labyrinthe player, I want the current rules in a form I can read, search and ask about, so that I can play by them.
- As anyone who plays, I want to propose a correction or a change in the tools I already use (chat, the web site, Word), so that the rulebooks improve without my learning git.
- As a member of the rules committee, I want every proposed change to arrive as a reviewable pull request with a rendered preview, so that nothing changes the rules without review.

## Business rules

1. The repository on GitHub is the single source of truth. Every change, from any channel, becomes a pull request against `main`; nothing else writes to the rules.
2. The rules committee decides: its members review and merge, on GitHub. No service merges, approves or pushes to `main`.
3. Anyone may propose a change or report a problem: they sign in (Google to start) and accept the contribution terms. Reading needs no account.
4. Rules content stays © The Labyrinthe Club Ltd.; contributors accept the contribution terms before their first proposal.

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

A feature does one thing. When a page needs "and also", that is a sub-feature. **Status** is `Existing` (built: summarised here only so new features can name it) or `Planned` with the phase that delivers it.

## Decisions so far

- **GitHub stays the source of truth.** Every channel ends in a pull request that the rules committee reviews and merges on GitHub. No service merges or pushes to `main`.
- **The rules committee decides; anyone may propose.** Anyone who signs in and accepts the contribution terms can suggest a change or report a problem. The committee reviews and merges, and can switch to approving new accounts first if open contributions are abused.
- **New services run on the homelab Kubernetes cluster**, through its existing ingress: the gateway (with the MCP server) and the public previews. The released site stays on GitHub Pages for now and can move to the cluster when a feature needs it (`platform::site_hosting`); the release PDFs stay on GitHub either way.
- **Contributors sign in with Google** to start; providers are pluggable. Nobody needs a GitHub account.
- **One gateway, several channels.** The MCP server, the site's "Suggest an edit" and the Word import are thin front ends; the rules live in the gateway.
- **Edits address units, not files**: a field of a data file or a section of a Markdown text, with a hash of the text it was read from, so stale edits are caught.

## Phases

| Phase | Delivers | Why first |
| --- | --- | --- |
| 1 · Foundations | Content index, public PR previews, hosting, toolchain image | Everything else addresses content through the index and shows results through previews. |
| 2 · Read | Gateway sync and search, the public MCP read tools, monitoring | Useful to every player at once, with no accounts and no governance questions. |
| 3 · Contribute | Identity (Google), proposals, issues, GitHub App, MCP write tools | The edit pipeline, proven with the smallest front end. |
| 4 · Suggest an edit | Unit markers on the site, the editor, "My suggestions" | Reaches people who don't use a chat assistant. |
| 5 · Word | Word export and tracked-changes import | The costliest channel, built on everything before it. |
| Later | Chapter prose units, quick previews, new entries, notifications, site on the cluster, upcoming-edition site | Valuable, but not needed to prove the approach. |

## Feature tree

- [Labyrinthe rulebooks](README.md) `labyrinthe::books` (Existing)
  - [Rules content](content/README.md) `labyrinthe::books::content` (Existing)
    - [Data files](content/data_files.md) `labyrinthe::books::content::data_files` (Existing)
    - [Schemas](content/schemas.md) `labyrinthe::books::content::schemas` (Existing)
    - [References](content/references.md) `labyrinthe::books::content::references` (Existing)
    - [Shared content](content/shared_content.md) `labyrinthe::books::content::shared_content` (Existing)
    - [Glossary](content/glossary.md) `labyrinthe::books::content::glossary` (Existing)
    - [Content index](content/index/README.md) `labyrinthe::books::content::index` (Planned · Phase 1 · Foundations)
      - [Units](content/index/units/README.md) `labyrinthe::books::content::index::units` (Planned · Phase 1 · Foundations)
        - [Data field units](content/index/units/data_fields.md) `labyrinthe::books::content::index::units::data_fields` (Planned · Phase 1 · Foundations)
        - [Markdown section units](content/index/units/markdown_sections.md) `labyrinthe::books::content::index::units::markdown_sections` (Planned · Phase 1 · Foundations)
        - [Chapter prose units](content/index/units/chapter_prose.md) `labyrinthe::books::content::index::units::chapter_prose` (Planned · Later)
      - [Entries](content/index/entries.md) `labyrinthe::books::content::index::entries` (Planned · Phase 1 · Foundations)
      - [Editions](content/index/editions.md) `labyrinthe::books::content::index::editions` (Planned · Phase 1 · Foundations)
      - [Index publishing](content/index/publish.md) `labyrinthe::books::content::index::publish` (Planned · Phase 1 · Foundations)
  - [Build](build/README.md) `labyrinthe::books::build` (Existing)
    - [Toolchain](build/toolchain.md) `labyrinthe::books::build::toolchain` (Existing)
    - [PDF build](build/pdf.md) `labyrinthe::books::build::pdf` (Existing)
    - [Changes PDF](build/changes_pdf.md) `labyrinthe::books::build::changes_pdf` (Existing)
  - [Web site](site/README.md) `labyrinthe::books::site` (Existing)
    - [Site pages](site/pages.md) `labyrinthe::books::site::pages` (Existing)
    - [Site search](site/search.md) `labyrinthe::books::site::search` (Existing)
    - [Upcoming edition site](site/main_edition.md) `labyrinthe::books::site::main_edition` (Planned · Later)
    - [Unit markers](site/unit_markers.md) `labyrinthe::books::site::unit_markers` (Planned · Phase 4 · Suggest an edit)
    - [Suggest an edit](site/suggest_edit/README.md) `labyrinthe::books::site::suggest_edit` (Planned · Phase 4 · Suggest an edit)
      - [Entry points](site/suggest_edit/entry_points.md) `labyrinthe::books::site::suggest_edit::entry_points` (Planned · Phase 4 · Suggest an edit)
      - [Editor](site/suggest_edit/editor.md) `labyrinthe::books::site::suggest_edit::editor` (Planned · Phase 4 · Suggest an edit)
      - [Submit a suggestion](site/suggest_edit/submit.md) `labyrinthe::books::site::suggest_edit::submit` (Planned · Phase 4 · Suggest an edit)
      - [Report a problem](site/suggest_edit/report_issue.md) `labyrinthe::books::site::suggest_edit::report_issue` (Planned · Phase 4 · Suggest an edit)
      - [My suggestions](site/suggest_edit/my_suggestions.md) `labyrinthe::books::site::suggest_edit::my_suggestions` (Planned · Phase 4 · Suggest an edit)
  - [Continuous integration](ci/README.md) `labyrinthe::books::ci` (Existing)
    - [Check](ci/check.md) `labyrinthe::books::ci::check` (Existing)
    - [Compare](ci/compare.md) `labyrinthe::books::ci::compare` (Existing)
    - [Labels](ci/labels.md) `labyrinthe::books::ci::labels` (Existing)
    - [Release](ci/release.md) `labyrinthe::books::ci::release` (Existing)
    - [Public previews](ci/previews/README.md) `labyrinthe::books::ci::previews` (Planned · Phase 1 · Foundations)
      - [Preview upload](ci/previews/upload.md) `labyrinthe::books::ci::previews::upload` (Planned · Phase 1 · Foundations)
      - [Preview links](ci/previews/links.md) `labyrinthe::books::ci::previews::links` (Planned · Phase 1 · Foundations)
      - [Preview retention](ci/previews/retention.md) `labyrinthe::books::ci::previews::retention` (Planned · Phase 1 · Foundations)
  - [Platform](platform/README.md) `labyrinthe::books::platform` (Planned · Phase 1 · Foundations)
    - [Hosting](platform/hosting.md) `labyrinthe::books::platform::hosting` (Planned · Phase 1 · Foundations)
    - [Toolchain image](platform/toolchain_image.md) `labyrinthe::books::platform::toolchain_image` (Planned · Phase 1 · Foundations)
    - [Site hosting](platform/site_hosting.md) `labyrinthe::books::platform::site_hosting` (Planned · Later)
    - [Storage](platform/storage.md) `labyrinthe::books::platform::storage` (Planned · Phase 1 · Foundations)
    - [Secrets](platform/secrets.md) `labyrinthe::books::platform::secrets` (Planned · Phase 1 · Foundations)
    - [Backups](platform/backups.md) `labyrinthe::books::platform::backups` (Planned · Phase 3 · Contribute)
    - [Monitoring](platform/monitoring.md) `labyrinthe::books::platform::monitoring` (Planned · Phase 2 · Read)
  - [Identity](identity/README.md) `labyrinthe::books::identity` (Planned · Phase 3 · Contribute)
    - [Sign-in](identity/login/README.md) `labyrinthe::books::identity::login` (Planned · Phase 3 · Contribute)
      - [Google sign-in](identity/login/google.md) `labyrinthe::books::identity::login::google` (Planned · Phase 3 · Contribute)
    - [Sessions](identity/sessions.md) `labyrinthe::books::identity::sessions` (Planned · Phase 3 · Contribute)
    - [Contributors](identity/contributors.md) `labyrinthe::books::identity::contributors` (Planned · Phase 3 · Contribute)
    - [Roles](identity/roles.md) `labyrinthe::books::identity::roles` (Planned · Phase 3 · Contribute)
    - [Contributor access](identity/access.md) `labyrinthe::books::identity::access` (Planned · Phase 3 · Contribute)
    - [Contribution terms](identity/contribution_terms.md) `labyrinthe::books::identity::contribution_terms` (Planned · Phase 3 · Contribute)
    - [Privacy](identity/privacy.md) `labyrinthe::books::identity::privacy` (Planned · Phase 3 · Contribute)
  - [Gateway](gateway/README.md) `labyrinthe::books::gateway` (Planned · Phase 2 · Read)
    - [Gateway API](gateway/api.md) `labyrinthe::books::gateway::api` (Planned · Phase 2 · Read)
    - [Content sync](gateway/content_sync.md) `labyrinthe::books::gateway::content_sync` (Planned · Phase 2 · Read)
    - [Search](gateway/search.md) `labyrinthe::books::gateway::search` (Planned · Phase 2 · Read)
    - [GitHub App](gateway/github_app.md) `labyrinthe::books::gateway::github_app` (Planned · Phase 2 · Read)
    - [Proposals](gateway/proposals/README.md) `labyrinthe::books::gateway::proposals` (Planned · Phase 3 · Contribute)
      - [Proposal preview](gateway/proposals/preview.md) `labyrinthe::books::gateway::proposals::preview` (Planned · Phase 3 · Contribute)
      - [Create a proposal](gateway/proposals/create.md) `labyrinthe::books::gateway::proposals::create` (Planned · Phase 3 · Contribute)
      - [Validation](gateway/proposals/validate/README.md) `labyrinthe::books::gateway::proposals::validate` (Planned · Phase 3 · Contribute)
        - [Scope check](gateway/proposals/validate/scope.md) `labyrinthe::books::gateway::proposals::validate::scope` (Planned · Phase 3 · Contribute)
        - [Schema check](gateway/proposals/validate/schema.md) `labyrinthe::books::gateway::proposals::validate::schema` (Planned · Phase 3 · Contribute)
        - [Format check](gateway/proposals/validate/format.md) `labyrinthe::books::gateway::proposals::validate::format` (Planned · Phase 3 · Contribute)
        - [Markdown check](gateway/proposals/validate/markdown.md) `labyrinthe::books::gateway::proposals::validate::markdown` (Planned · Phase 3 · Contribute)
        - [Reference check](gateway/proposals/validate/references.md) `labyrinthe::books::gateway::proposals::validate::references` (Planned · Phase 3 · Contribute)
        - [Glossary check](gateway/proposals/validate/glossary.md) `labyrinthe::books::gateway::proposals::validate::glossary` (Planned · Phase 3 · Contribute)
      - [Staleness](gateway/proposals/staleness.md) `labyrinthe::books::gateway::proposals::staleness` (Planned · Phase 3 · Contribute)
      - [Pull request](gateway/proposals/pull_request.md) `labyrinthe::books::gateway::proposals::pull_request` (Planned · Phase 3 · Contribute)
      - [Attribution](gateway/proposals/attribution.md) `labyrinthe::books::gateway::proposals::attribution` (Planned · Phase 3 · Contribute)
      - [Proposal status](gateway/proposals/status.md) `labyrinthe::books::gateway::proposals::status` (Planned · Phase 3 · Contribute)
      - [Review feedback](gateway/proposals/feedback.md) `labyrinthe::books::gateway::proposals::feedback` (Planned · Phase 3 · Contribute)
      - [Revise a proposal](gateway/proposals/revise.md) `labyrinthe::books::gateway::proposals::revise` (Planned · Phase 3 · Contribute)
      - [Withdraw a proposal](gateway/proposals/withdraw.md) `labyrinthe::books::gateway::proposals::withdraw` (Planned · Phase 3 · Contribute)
      - [Quick preview](gateway/proposals/quick_preview.md) `labyrinthe::books::gateway::proposals::quick_preview` (Planned · Later)
      - [New entries](gateway/proposals/new_entry.md) `labyrinthe::books::gateway::proposals::new_entry` (Planned · Later)
    - [Issues](gateway/issues/README.md) `labyrinthe::books::gateway::issues` (Planned · Phase 3 · Contribute)
      - [Report an issue](gateway/issues/report.md) `labyrinthe::books::gateway::issues::report` (Planned · Phase 3 · Contribute)
      - [Duplicate detection](gateway/issues/duplicates.md) `labyrinthe::books::gateway::issues::duplicates` (Planned · Phase 3 · Contribute)
    - [Abuse controls](gateway/abuse_controls/README.md) `labyrinthe::books::gateway::abuse_controls` (Planned · Phase 2 · Read)
      - [Rate limits](gateway/abuse_controls/rate_limits.md) `labyrinthe::books::gateway::abuse_controls::rate_limits` (Planned · Phase 2 · Read)
      - [Size limits](gateway/abuse_controls/size_limits.md) `labyrinthe::books::gateway::abuse_controls::size_limits` (Planned · Phase 3 · Contribute)
      - [New contributors](gateway/abuse_controls/new_contributors.md) `labyrinthe::books::gateway::abuse_controls::new_contributors` (Planned · Phase 3 · Contribute)
    - [Audit log](gateway/audit_log.md) `labyrinthe::books::gateway::audit_log` (Planned · Phase 3 · Contribute)
    - [Notifications](gateway/notifications.md) `labyrinthe::books::gateway::notifications` (Planned · Later)
  - [MCP server](mcp/README.md) `labyrinthe::books::mcp` (Planned · Phase 2 · Read)
    - [MCP endpoints](mcp/server.md) `labyrinthe::books::mcp::server` (Planned · Phase 2 · Read)
    - [MCP authorization](mcp/auth.md) `labyrinthe::books::mcp::auth` (Planned · Phase 3 · Contribute)
    - [Server instructions](mcp/instructions.md) `labyrinthe::books::mcp::instructions` (Planned · Phase 2 · Read)
    - [Read tools](mcp/read/README.md) `labyrinthe::books::mcp::read` (Planned · Phase 2 · Read)
      - [list_books](mcp/read/list_books.md) `labyrinthe::books::mcp::read::list_books` (Planned · Phase 2 · Read)
      - [get_book_outline](mcp/read/get_book_outline.md) `labyrinthe::books::mcp::read::get_book_outline` (Planned · Phase 2 · Read)
      - [search_books](mcp/read/search_books.md) `labyrinthe::books::mcp::read::search_books` (Planned · Phase 2 · Read)
      - [get_entry](mcp/read/get_entry.md) `labyrinthe::books::mcp::read::get_entry` (Planned · Phase 2 · Read)
      - [find_references](mcp/read/find_references.md) `labyrinthe::books::mcp::read::find_references` (Planned · Phase 2 · Read)
      - [get_glossary](mcp/read/get_glossary.md) `labyrinthe::books::mcp::read::get_glossary` (Planned · Phase 2 · Read)
      - [get_word_export](mcp/read/get_word_export.md) `labyrinthe::books::mcp::read::get_word_export` (Planned · Phase 5 · Word)
    - [Write tools](mcp/write/README.md) `labyrinthe::books::mcp::write` (Planned · Phase 3 · Contribute)
      - [preview_change](mcp/write/preview_change.md) `labyrinthe::books::mcp::write::preview_change` (Planned · Phase 3 · Contribute)
      - [propose_change](mcp/write/propose_change.md) `labyrinthe::books::mcp::write::propose_change` (Planned · Phase 3 · Contribute)
      - [proposal_status](mcp/write/proposal_status.md) `labyrinthe::books::mcp::write::proposal_status` (Planned · Phase 3 · Contribute)
      - [list_my_proposals](mcp/write/list_my_proposals.md) `labyrinthe::books::mcp::write::list_my_proposals` (Planned · Phase 3 · Contribute)
      - [reply_to_feedback](mcp/write/reply_to_feedback.md) `labyrinthe::books::mcp::write::reply_to_feedback` (Planned · Phase 3 · Contribute)
      - [revise_proposal](mcp/write/revise_proposal.md) `labyrinthe::books::mcp::write::revise_proposal` (Planned · Phase 3 · Contribute)
      - [withdraw_proposal](mcp/write/withdraw_proposal.md) `labyrinthe::books::mcp::write::withdraw_proposal` (Planned · Phase 3 · Contribute)
      - [report_rules_issue](mcp/write/report_rules_issue.md) `labyrinthe::books::mcp::write::report_rules_issue` (Planned · Phase 3 · Contribute)
  - [Word round trip](word/README.md) `labyrinthe::books::word` (Planned · Phase 5 · Word)
    - [Word export](word/export/README.md) `labyrinthe::books::word::export` (Planned · Phase 5 · Word)
      - [Render](word/export/render.md) `labyrinthe::books::word::export::render` (Planned · Phase 5 · Word)
      - [Anchors](word/export/anchors.md) `labyrinthe::books::word::export::anchors` (Planned · Phase 5 · Word)
      - [Export metadata](word/export/metadata.md) `labyrinthe::books::word::export::metadata` (Planned · Phase 5 · Word)
      - [Download](word/export/download.md) `labyrinthe::books::word::export::download` (Planned · Phase 5 · Word)
    - [Word import](word/import/README.md) `labyrinthe::books::word::import` (Planned · Phase 5 · Word)
      - [Upload](word/import/upload.md) `labyrinthe::books::word::import::upload` (Planned · Phase 5 · Word)
      - [Verify](word/import/verify.md) `labyrinthe::books::word::import::verify` (Planned · Phase 5 · Word)
      - [Tracked changes](word/import/tracked_changes.md) `labyrinthe::books::word::import::tracked_changes` (Planned · Phase 5 · Word)
      - [Untracked changes](word/import/untracked_changes.md) `labyrinthe::books::word::import::untracked_changes` (Planned · Phase 5 · Word)
      - [Formatting changes](word/import/formatting.md) `labyrinthe::books::word::import::formatting` (Planned · Phase 5 · Word)
      - [Comments](word/import/comments.md) `labyrinthe::books::word::import::comments` (Planned · Phase 5 · Word)
      - [Unsupported edits](word/import/unsupported.md) `labyrinthe::books::word::import::unsupported` (Planned · Phase 5 · Word)
      - [Apply](word/import/apply.md) `labyrinthe::books::word::import::apply` (Planned · Phase 5 · Word)
      - [Import report](word/import/report.md) `labyrinthe::books::word::import::report` (Planned · Phase 5 · Word)
