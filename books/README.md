# Books

One folder per rulebook, plus `lib/` (shared by every book) and `site.typ` (the web site).

A book folder holds:

- `book.yaml`: the title, the cover and the chapter order. `index` in the chapter list places the index.
- `main.typ`: renders `book.yaml` as the PDF (`#book-pdf("<book>")`).
- `chapters/`: one `.typ` file per chapter in `book.yaml`. Chapters mostly arrange content: they pull prose from `text/` and data from `data/`.
- `text/`: the chapters' prose, as Markdown, read with `prose(read("../text/<name>.md"))`.
- `data/`: tables, classes, races and other repeated entries, one YAML file per entry, rendered by the components in `lib/`. `_files.yaml` is generated (`devbox run generate`) so a chapter can include every file in a folder. A folder's optional `_order.yaml` sets that order.
- `assets/`: images such as the cover.

To add a book, copy an existing book's `book.yaml` and `main.typ` into `books/<name>/`, change the name in `main.typ`, and add its chapters. The build, the web site and CI find it on their own.
