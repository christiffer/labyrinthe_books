# Books

One folder per rulebook, plus `lib/` (shared by every book), `site.typ` (the web site) and `_order.yaml`, the books in groups (#490): each a `group` name and its `books`, in the order the site lists them, under the group's name. It must name every book folder once, in one group, or the build fails.

A book folder holds:

- `book.yaml`: the title, the cover (above the title, or with `cover_background: true` behind it), the source rulebook and the chapter order. `index` in the chapter list places the index.
- `main.typ`: renders `book.yaml` as the PDF (`#book-pdf("<book>")`).
- `chapters/`: one `.typ` file per chapter in `book.yaml`. Chapters mostly arrange content: they pull prose from `text/` and data from `data/`.
- `text/`: the chapters' prose, as Markdown, read with `prose(read("../text/<name>.md"))`.
- `data/`: tables, classes, races and other repeated entries, one YAML file per entry, rendered by the components in `lib/`. `_files.yaml` is generated (`devbox run generate`) so a chapter can include every file in a folder. A folder's optional `_order.yaml` sets that order.
- `assets/`: images such as the cover.

A chapter can include another book's text or data by its root-relative path (`read("/books/<other>/text/<name>.md")`), when two books print the same text: one file in the book it belongs to, so a change reaches both. Inside a Markdown prose field, a line `<!-- include: /books/<other>/text/<name>.md -->` (or `….yaml#<field>`) does the same, and a post-8th table's row can be the path of another book's ability file. See "Shared content" in `CLAUDE.md`.

To add a book, run `devbox run new-book <name> "<Title>" "<Folder>/<File>.pdf"`. It creates `book.yaml` (with `source`, the rulebook PDF it is transcribed from), `main.typ`, an empty introduction and the cover, and adds the book at the end of the last group in `_order.yaml` (move it to the group it belongs in, e.g. beside the other books of a series). Then add its chapters. The build, the web site and CI find it on their own. The `convert-book` Claude Code skill (`.claude/skills/convert-book/`) describes the whole conversion: a plan on the book's issue, then a chunk of pages at a time, checked with `devbox run proof`.
