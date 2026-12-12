---
fqn: labyrinthe::books::content::glossary
title: Glossary
status: existing
planned_changes: [rules_in_chat]
uses: []
depends_on: []
---

<!-- The front matter and the Overview, User stories and Business rules sections are written by hand; the rest is generated from the front matter of every page by scripts/product.sh (devbox run product). -->

# Glossary

`labyrinthe::books::content::glossary`

| | |
| --- | --- |
| Status | Existing · changes planned in Rules in chat |
| Parent | [`labyrinthe::books::content`](README.md) |

## Overview

A list of setting terms and names that look like typos but are right ("Exostance", "Commisant").

## User stories

- As a member of the rules committee, I want terms that look like typos recorded, so that nobody "fixes" them.

## Business rules

1. A term confirmed as correct is added to the glossary, so the question isn't asked again.
2. *Planned in Rules in chat:* Chat assistants are given the glossary, so that they don't "correct" a listed term either.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::chat`](../chat/README.md): Rules in chat (planned: Rules in chat)
- [`labyrinthe::books::suggestions::before_sending`](../suggestions/before_sending.md): Checks before sending (planned: Suggestions)
