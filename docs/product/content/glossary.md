# Glossary

`labyrinthe::books::content::glossary`

| | |
| --- | --- |
| Status | Existing · changes planned in Read MCP |
| Parent | [`labyrinthe::books::content`](README.md) |

## Overview

`GLOSSARY.md`: setting terms and names that look wrong but are right ("Exostance", "Commisant").

## User stories

- As a member of the rules committee, I want terms that look like typos recorded, so that nobody "fixes" them.

## Business rules

1. *Planned in Read MCP:* Served to assistants through the MCP server, so that they don't "correct" a listed term either.

## Uses

Features it calls or builds on while it runs.

None.

## Depends on

Features that must be delivered before it can be.

None.

## Used by

Features that use or depend on this one.

- [`labyrinthe::books::mcp::read::get_glossary`](../mcp/read/get_glossary.md): get_glossary
- [`labyrinthe::books::gateway::proposals::validate::glossary`](../gateway/proposals/validate/glossary.md): Glossary check
