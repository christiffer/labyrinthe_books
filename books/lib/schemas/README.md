# Schemas

A JSON Schema for each kind of data file and for `book.yaml`. Each schema's `description` says what it is for and which component renders it. `common.schema.json` holds the definitions they share (`id`, `cost`, a cost table), and no data file names it.

Every post-8th ability, in any book, is a `post-8th-ability.schema.json`: a file of its own, or an item of an `ability-table` or a `race-table` (which may instead give the path of another book's ability file).

- `book`: a book's `book.yaml`.
- `class`, `cost-table`, `level-table`: classes (with their "at 8th level" section, `at_8th`, which `scripts/check-at-8th.sh` compares with their by-level tables) and their multi-class costs and levels.
- `race`, `race-table`, `ability-table`: races and the post-8th ability tables.
- `power`: a neuronic ability, spell, miracle or evocation.
- `status`, `status-costs`: social statuses and their shared cost tables.
- `titled-table`: a table as printed.
- `levelled-entry`: an entry built up in levels, each with a score, a description and effects (a Capital Building).
- `feature`: a titled entry with a prerequisite line and a description (a Cities and Wilds archetype).
- `stat-entry`: an entry with its stats one to a line (a building, ship or troop).
- `guild`: a guild, church or faction, with its sections, benefit tiers and statuses (the Guild Directory).

A data file names its schema on its first line:

```yaml
# yaml-language-server: $schema=../../../lib/schemas/class.schema.json
```

Editors with the YAML language server use it for autocomplete and error checking, and `scripts/check-schemas.sh` (the pre-commit hook and CI) rejects a file that doesn't match. A file without that line isn't checked, so copy it into new files.

When you change what a component reads, change its schema too.
