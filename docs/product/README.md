# Labyrinthe rulebooks

`labyrinthe::books`

| | |
| --- | --- |
| Status | Existing |
| Sub-features | [`labyrinthe::books::content`](content/README.md)<br>[`labyrinthe::books::build`](build/README.md)<br>[`labyrinthe::books::site`](site/README.md)<br>[`labyrinthe::books::ci`](ci/README.md)<br>[`labyrinthe::books::platform`](platform/README.md)<br>[`labyrinthe::books::gateway`](gateway/README.md)<br>[`labyrinthe::books::mcp`](mcp/README.md)<br>[`labyrinthe::books::identity`](identity/README.md)<br>[`labyrinthe::books::word`](word/README.md) |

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

## Roadmap

Planned work comes in milestones, each building on the one before. A planned feature's **Status** is `Planned` with its milestone. A milestone may also change an existing feature, or one from an earlier milestone: those rules are marked *Planned in <milestone>*, and the feature's status lists the milestones that change it. A milestone places its features wherever they belong in the hierarchy, under existing features too. Numbers in planned rules (limits, retention) are defaults to confirm.

| Milestone | Delivers |
| --- | --- |
| Read MCP | A public MCP server for reading, searching and asking about the rules, on a gateway in the homelab cluster, over an index of the books. |
| Suggestions | Anyone signs in with Google and suggests a change (from chat or from the site) or reports a problem; each suggestion becomes a pull request with a public preview, which the committee fixes up, merges or closes. |
| Word round trip | Download a chapter as Word, edit with Track Changes, upload: the tracked changes become a suggestion. |

## Decisions

- **GitHub stays the source of truth.** Every change ends in a pull request that the rules committee reviews and merges on GitHub. No service merges or pushes to `main`.
- **New services run on the homelab Kubernetes cluster**, through its existing ingress. The released site stays on GitHub Pages and can move to the cluster if a feature needs it; the release PDFs stay on GitHub either way.
- **One gateway, several channels.** The MCP server and later front ends are thin; the business rules live in the gateway.
- **Reading defaults to the released rules**; the state of `main` is available on request.

- **Anyone may suggest; the committee decides.** Contributors sign in with Google (more providers later) and accept the contribution terms; nobody needs a GitHub account and there is no approval step. Suspension deals with abuse.
- **A suggestion's life ends at its pull request.** The committee fixes up, merges or closes it on GitHub. The gateway tracks no status and sends no notifications; contributors follow the public PR.
- **No staleness checks.** A suggestion branches from the commit its text was read at, so it never silently overwrites a later change; if `main` has moved, the committee resolves it on the PR.
- **Edits address units**: a field of a data file or a section of a Markdown text. Prose written directly in Typst chapters can be reported, not edited.

- **Word imports apply tracked changes only**, inside the anchored text; everything else is reported, never guessed.


## Feature tree

- [Labyrinthe rulebooks](README.md) `labyrinthe::books` (Existing)
  - [Rules content](content/README.md) `labyrinthe::books::content` (Existing)
    - [Data files](content/data_files.md) `labyrinthe::books::content::data_files` (Existing · changes planned in Suggestions)
    - [Schemas](content/schemas.md) `labyrinthe::books::content::schemas` (Existing)
    - [References](content/references.md) `labyrinthe::books::content::references` (Existing · changes planned in Suggestions)
    - [Shared content](content/shared_content.md) `labyrinthe::books::content::shared_content` (Existing)
    - [Glossary](content/glossary.md) `labyrinthe::books::content::glossary` (Existing · changes planned in Read MCP)
    - [Content index](content/index/README.md) `labyrinthe::books::content::index` (Planned · Read MCP)
      - [Entries](content/index/entries.md) `labyrinthe::books::content::index::entries` (Planned · Read MCP · changes planned in Suggestions)
      - [Editions](content/index/editions.md) `labyrinthe::books::content::index::editions` (Planned · Read MCP · changes planned in Suggestions)
      - [Index publishing](content/index/publish.md) `labyrinthe::books::content::index::publish` (Planned · Read MCP)
      - [Units](content/index/units/README.md) `labyrinthe::books::content::index::units` (Planned · Suggestions)
        - [Data field units](content/index/units/data_fields.md) `labyrinthe::books::content::index::units::data_fields` (Planned · Suggestions)
        - [Markdown section units](content/index/units/markdown_sections.md) `labyrinthe::books::content::index::units::markdown_sections` (Planned · Suggestions)
  - [Build](build/README.md) `labyrinthe::books::build` (Existing)
    - [Toolchain](build/toolchain/README.md) `labyrinthe::books::build::toolchain` (Existing · changes planned in Read MCP)
      - [Toolchain image](build/toolchain/image.md) `labyrinthe::books::build::toolchain::image` (Planned · Read MCP · changes planned in Word round trip)
    - [PDF build](build/pdf.md) `labyrinthe::books::build::pdf` (Existing)
    - [Changes PDF](build/changes_pdf.md) `labyrinthe::books::build::changes_pdf` (Existing)
  - [Web site](site/README.md) `labyrinthe::books::site` (Existing)
    - [Site pages](site/pages/README.md) `labyrinthe::books::site::pages` (Existing · changes planned in Suggestions · changes planned in Word round trip)
      - [Unit markers](site/pages/unit_markers.md) `labyrinthe::books::site::pages::unit_markers` (Planned · Suggestions)
    - [Site search](site/search.md) `labyrinthe::books::site::search` (Existing)
    - [Suggest an edit](site/suggest_edit/README.md) `labyrinthe::books::site::suggest_edit` (Planned · Suggestions)
      - [Entry points](site/suggest_edit/entry_points.md) `labyrinthe::books::site::suggest_edit::entry_points` (Planned · Suggestions)
      - [Editor](site/suggest_edit/editor.md) `labyrinthe::books::site::suggest_edit::editor` (Planned · Suggestions)
      - [Submit a suggestion](site/suggest_edit/submit.md) `labyrinthe::books::site::suggest_edit::submit` (Planned · Suggestions)
      - [Report a problem](site/suggest_edit/report_issue.md) `labyrinthe::books::site::suggest_edit::report_issue` (Planned · Suggestions)
  - [Continuous integration](ci/README.md) `labyrinthe::books::ci` (Existing)
    - [Check](ci/check.md) `labyrinthe::books::ci::check` (Existing · changes planned in Read MCP)
    - [Compare](ci/compare.md) `labyrinthe::books::ci::compare` (Existing · changes planned in Suggestions)
    - [Labels](ci/labels.md) `labyrinthe::books::ci::labels` (Existing · changes planned in Suggestions)
    - [Release](ci/release.md) `labyrinthe::books::ci::release` (Existing · changes planned in Read MCP)
    - [Public previews](ci/previews/README.md) `labyrinthe::books::ci::previews` (Planned · Suggestions)
      - [Preview upload](ci/previews/upload.md) `labyrinthe::books::ci::previews::upload` (Planned · Suggestions)
      - [Preview retention](ci/previews/retention.md) `labyrinthe::books::ci::previews::retention` (Planned · Suggestions)
  - [Platform](platform/README.md) `labyrinthe::books::platform` (Planned · Read MCP)
    - [Hosting](platform/hosting.md) `labyrinthe::books::platform::hosting` (Planned · Read MCP · changes planned in Suggestions · changes planned in Word round trip)
    - [Secrets](platform/secrets.md) `labyrinthe::books::platform::secrets` (Planned · Read MCP · changes planned in Suggestions)
    - [Monitoring](platform/monitoring.md) `labyrinthe::books::platform::monitoring` (Planned · Read MCP · changes planned in Suggestions)
    - [Storage](platform/storage.md) `labyrinthe::books::platform::storage` (Planned · Suggestions · changes planned in Word round trip)
    - [Backups](platform/backups.md) `labyrinthe::books::platform::backups` (Planned · Suggestions)
  - [Gateway](gateway/README.md) `labyrinthe::books::gateway` (Planned · Read MCP · changes planned in Suggestions)
    - [Gateway API](gateway/api.md) `labyrinthe::books::gateway::api` (Planned · Read MCP · changes planned in Suggestions)
    - [Content sync](gateway/content_sync.md) `labyrinthe::books::gateway::content_sync` (Planned · Read MCP · changes planned in Suggestions)
    - [Search](gateway/search.md) `labyrinthe::books::gateway::search` (Planned · Read MCP)
    - [Abuse controls](gateway/abuse_controls/README.md) `labyrinthe::books::gateway::abuse_controls` (Planned · Read MCP)
      - [Rate limits](gateway/abuse_controls/rate_limits.md) `labyrinthe::books::gateway::abuse_controls::rate_limits` (Planned · Read MCP)
      - [Contribution limits](gateway/abuse_controls/contribution_limits.md) `labyrinthe::books::gateway::abuse_controls::contribution_limits` (Planned · Suggestions · changes planned in Word round trip)
    - [GitHub App](gateway/github_app.md) `labyrinthe::books::gateway::github_app` (Planned · Suggestions)
    - [Proposals](gateway/proposals/README.md) `labyrinthe::books::gateway::proposals` (Planned · Suggestions)
      - [Proposal preview](gateway/proposals/preview.md) `labyrinthe::books::gateway::proposals::preview` (Planned · Suggestions)
      - [Create a proposal](gateway/proposals/create.md) `labyrinthe::books::gateway::proposals::create` (Planned · Suggestions)
      - [Validation](gateway/proposals/validate/README.md) `labyrinthe::books::gateway::proposals::validate` (Planned · Suggestions)
        - [Scope check](gateway/proposals/validate/scope.md) `labyrinthe::books::gateway::proposals::validate::scope` (Planned · Suggestions)
        - [Schema check](gateway/proposals/validate/schema.md) `labyrinthe::books::gateway::proposals::validate::schema` (Planned · Suggestions)
        - [Format check](gateway/proposals/validate/format.md) `labyrinthe::books::gateway::proposals::validate::format` (Planned · Suggestions)
        - [Markdown check](gateway/proposals/validate/markdown.md) `labyrinthe::books::gateway::proposals::validate::markdown` (Planned · Suggestions)
        - [Reference check](gateway/proposals/validate/references.md) `labyrinthe::books::gateway::proposals::validate::references` (Planned · Suggestions)
        - [Glossary check](gateway/proposals/validate/glossary.md) `labyrinthe::books::gateway::proposals::validate::glossary` (Planned · Suggestions)
      - [Pull request](gateway/proposals/pull_request.md) `labyrinthe::books::gateway::proposals::pull_request` (Planned · Suggestions · changes planned in Word round trip)
      - [Attribution](gateway/proposals/attribution.md) `labyrinthe::books::gateway::proposals::attribution` (Planned · Suggestions)
    - [Issues](gateway/issues/README.md) `labyrinthe::books::gateway::issues` (Planned · Suggestions)
      - [Report an issue](gateway/issues/report.md) `labyrinthe::books::gateway::issues::report` (Planned · Suggestions)
  - [MCP server](mcp/README.md) `labyrinthe::books::mcp` (Planned · Read MCP)
    - [MCP endpoint](mcp/server.md) `labyrinthe::books::mcp::server` (Planned · Read MCP · changes planned in Suggestions)
    - [Server instructions](mcp/instructions.md) `labyrinthe::books::mcp::instructions` (Planned · Read MCP · changes planned in Suggestions)
    - [Read tools](mcp/read/README.md) `labyrinthe::books::mcp::read` (Planned · Read MCP)
      - [list_books](mcp/read/list_books.md) `labyrinthe::books::mcp::read::list_books` (Planned · Read MCP)
      - [get_book_outline](mcp/read/get_book_outline.md) `labyrinthe::books::mcp::read::get_book_outline` (Planned · Read MCP)
      - [search_books](mcp/read/search_books.md) `labyrinthe::books::mcp::read::search_books` (Planned · Read MCP)
      - [get_entry](mcp/read/get_entry.md) `labyrinthe::books::mcp::read::get_entry` (Planned · Read MCP)
      - [find_references](mcp/read/find_references.md) `labyrinthe::books::mcp::read::find_references` (Planned · Read MCP)
      - [get_glossary](mcp/read/get_glossary.md) `labyrinthe::books::mcp::read::get_glossary` (Planned · Read MCP)
      - [get_word_export](mcp/read/get_word_export.md) `labyrinthe::books::mcp::read::get_word_export` (Planned · Word round trip)
    - [MCP authorization](mcp/auth.md) `labyrinthe::books::mcp::auth` (Planned · Suggestions)
    - [Write tools](mcp/write/README.md) `labyrinthe::books::mcp::write` (Planned · Suggestions)
      - [preview_change](mcp/write/preview_change.md) `labyrinthe::books::mcp::write::preview_change` (Planned · Suggestions)
      - [propose_change](mcp/write/propose_change.md) `labyrinthe::books::mcp::write::propose_change` (Planned · Suggestions)
      - [report_rules_issue](mcp/write/report_rules_issue.md) `labyrinthe::books::mcp::write::report_rules_issue` (Planned · Suggestions)
      - [get_editable_units](mcp/write/get_editable_units.md) `labyrinthe::books::mcp::write::get_editable_units` (Planned · Suggestions)
  - [Identity](identity/README.md) `labyrinthe::books::identity` (Planned · Suggestions)
    - [Sign-in](identity/login/README.md) `labyrinthe::books::identity::login` (Planned · Suggestions)
      - [Google sign-in](identity/login/google.md) `labyrinthe::books::identity::login::google` (Planned · Suggestions)
    - [Sessions](identity/sessions.md) `labyrinthe::books::identity::sessions` (Planned · Suggestions)
    - [Contributors](identity/contributors.md) `labyrinthe::books::identity::contributors` (Planned · Suggestions)
    - [Roles](identity/roles.md) `labyrinthe::books::identity::roles` (Planned · Suggestions)
    - [Contribution terms](identity/contribution_terms.md) `labyrinthe::books::identity::contribution_terms` (Planned · Suggestions)
    - [Privacy](identity/privacy.md) `labyrinthe::books::identity::privacy` (Planned · Suggestions)
  - [Word round trip](word/README.md) `labyrinthe::books::word` (Planned · Word round trip)
    - [Word export](word/export/README.md) `labyrinthe::books::word::export` (Planned · Word round trip)
      - [Render](word/export/render.md) `labyrinthe::books::word::export::render` (Planned · Word round trip)
      - [Anchors](word/export/anchors.md) `labyrinthe::books::word::export::anchors` (Planned · Word round trip)
      - [Export metadata](word/export/metadata.md) `labyrinthe::books::word::export::metadata` (Planned · Word round trip)
      - [Download](word/export/download.md) `labyrinthe::books::word::export::download` (Planned · Word round trip)
    - [Word import](word/import/README.md) `labyrinthe::books::word::import` (Planned · Word round trip)
      - [Upload](word/import/upload.md) `labyrinthe::books::word::import::upload` (Planned · Word round trip)
      - [Verify](word/import/verify.md) `labyrinthe::books::word::import::verify` (Planned · Word round trip)
      - [Tracked changes](word/import/tracked_changes.md) `labyrinthe::books::word::import::tracked_changes` (Planned · Word round trip)
      - [Untracked changes](word/import/untracked_changes.md) `labyrinthe::books::word::import::untracked_changes` (Planned · Word round trip)
      - [Formatting changes](word/import/formatting.md) `labyrinthe::books::word::import::formatting` (Planned · Word round trip)
      - [Comments](word/import/comments.md) `labyrinthe::books::word::import::comments` (Planned · Word round trip)
      - [Unsupported edits](word/import/unsupported.md) `labyrinthe::books::word::import::unsupported` (Planned · Word round trip)
      - [Apply](word/import/apply.md) `labyrinthe::books::word::import::apply` (Planned · Word round trip)
      - [Import report](word/import/report.md) `labyrinthe::books::word::import::report` (Planned · Word round trip)
