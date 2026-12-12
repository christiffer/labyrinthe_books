# Sign-in

`labyrinthe::books::identity::login`

| | |
| --- | --- |
| Status | Planned · Phase 3 · Contribute |
| Parent | [`labyrinthe::books::identity`](../README.md) |
| Sub-features | [`labyrinthe::books::identity::login::google`](google.md) |

## Overview

Signing in through an external identity provider. Google first; providers are pluggable so others (Discord, Apple, email links) can be added later.

## User stories

- As a club member, I want to sign in with an account I already have, so that I don't manage another password.

## Business rules

1. OpenID Connect; the gateway stores no passwords.
2. A contributor is identified by (provider, subject), never by email, so a changed email keeps the account.
3. Adding a provider later must not change existing accounts; linking a second provider to one account is a later feature.

## Uses

Features it calls or builds on while it runs.

- [`labyrinthe::books::identity::sessions`](../sessions.md): Sessions
- [`labyrinthe::books::identity::contributors`](../contributors.md): Contributors

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::site::suggest_edit`](../../site/suggest_edit/README.md): Suggest an edit
- [`labyrinthe::books::site::suggest_edit::editor`](../../site/suggest_edit/editor.md): Editor
- [`labyrinthe::books::site::suggest_edit::report_issue`](../../site/suggest_edit/report_issue.md): Report a problem
- [`labyrinthe::books::gateway::proposals`](../../gateway/proposals/README.md): Proposals
- [`labyrinthe::books::mcp::auth`](../../mcp/auth.md): MCP authorization
- [`labyrinthe::books::word::import::upload`](../../word/import/upload.md): Upload
