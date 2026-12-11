# Schemas

A JSON Schema for each kind of data file and for `book.yaml`. Each schema's `description` says what it is for and which component renders it. `common.schema.json` holds the definitions they share (`id`, `cost`, a cost table), and no data file names it.

Every post-8th ability, in any book, is a `post-8th-ability.schema.json`: a file of its own, or an item of an `ability-table` or a `race-table`.

A data file names its schema on its first line:

```yaml
# yaml-language-server: $schema=../../../lib/schemas/class.schema.json
```

Editors with the YAML language server use it for autocomplete and error checking, and `scripts/check-schemas.sh` (the pre-commit hook and CI) rejects a file that doesn't match. A file without that line isn't checked, so copy it into new files.

When you change what a component reads, change its schema too.
