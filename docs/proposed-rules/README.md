# New Rules review book (unapproved)

The editable source is `Labyrinthe-New-Rules.md`. This is not a current
rulebook. It intentionally lives outside `books/` and is absent from
`books/_order.yaml`, so neither releases, the public rules site nor the
rules index include it.

Run from the repository root:

```sh
devbox run -- bash docs/proposed-rules/build-review.sh
```

Open `build/review/new-rules-draft.pdf`. The formatter reads the Markdown
register, converts its tables to the shared `ability-table` and
`titled-table` components, and uses `book()`, `book-chapter()`, and
`book-index()` from the official library. The template supplies the fonts,
cover/logo, colour, heading styles, table rules, links, page numbers and
contents. The cover is typeset (not new artwork) and clearly marks the
document unapproved. The source's manual contents is superseded in the PDF
by the automatic linked outline.

The New Rules preview workflow builds the PDF on relevant pull requests
and uploads it as a separate review artifact. It does not change the
release workflow or generate a published rules index. All draft text is
new relative to main; there is no released-book changes PDF for this
register. Once the Club approves a specific proposal, use a separate issue
and PR to integrate it into the appropriate existing book, where the normal
highlighted comparison applies.
