# Schemas

A JSON Schema for each kind of data file and for `book.yaml`. Each schema's `description` says what it is for and which component renders it.

A data file names its schema on its first line:

```yaml
# yaml-language-server: $schema=../../../lib/schemas/class.schema.json
```

Editors with the YAML language server use it for autocomplete and error checking, and `scripts/check-schemas.sh` (the pre-commit hook and CI) rejects a file that doesn't match. A file without that line isn't checked, so copy it into new files.

When you change what a component reads, change its schema too.

A plain titled entry with a prerequisite line and a description (a Cities and Wilds archetype) is a `feature.schema.json`, rendered by `feature-entry()`.
