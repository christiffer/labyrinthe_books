# Shared library

The template, components and helpers every book uses. Import them with root-relative paths, e.g. `#import "/books/lib/components.typ": class-entry`.

- `book.typ`: the book template (page, cover, headings, table of contents), `book-pdf()` and `load-book()`, which read a book's `book.yaml`, and `book-index()`.
- `components.typ`: renders data files: classes (as 8th-level characters, and their by-level tables), life scales (likewise), races, statuses, powers, features (e.g. archetypes), levelled entries (Capital Buildings), stat entries (buildings, ships, troops), guilds and the ability, level, cost and race tables.
- `data.typ`: `each-file()` and friends, for including every file in a data folder (via the book's generated `data/_files.yaml`), and `at-8th-classes()`, the class files with an "at 8th level" section (#600).
- `markdown.typ`: `prose()`, which renders the Markdown in `text/*.md` and in data files' prose fields. Its `<glyph>` tag types a glyph in a book font (a rune), and a line `<!-- include: /books/<book>/….md -->` (or `….yaml#<field>`) is another file's text (shared content). `prose-from()` prints another file's text from a chapter. Pins the cmarker version.
- `refs.typ`: references between sections and entries, in one book or across books: an anchor on every heading and table entry, and `xref()`, which Markdown links to `#<target>` use (#36). `shared-from()` marks shared content for the rules index (#555). On the site, with `suggest-url`, each anchor also holds a "Suggest an edit" link (#564).
- `index.typ`: pins the in-dexter version. Import `index` and `make-index` from here.
- `theme.typ`: the Labyrinthe look, from the Cities and Wilds rulebook: colours, fonts and `display()` for titles. The PDFs and the site (its generated `theme.css`) both use it.
- `changes.typ`: renders the change marks in a "changes" PDF (`devbox run changes`). It does nothing in an ordinary build.
- `site.css`: the web site's stylesheet. Its fonts and red come from `theme.css`, which `books/site.typ` generates from `theme.typ`.
- `site/chat.md`: the web site's page on connecting a chat assistant to the books (Rules in chat, #509), when the site is built with `CHAT_URL` (`{{CHAT_URL}}` in it is that address). The project's own text, not the club's: GPL like the code (`COPYRIGHT.md`). `site/chat-contribute.md` follows it when the site is also built with `SUGGEST_URL` (Suggestions, #563): the contributor's address, `{{CONTRIBUTE_URL}}`, the suggest page's with `/contribute/mcp` for `/contribute/suggest`.
- `schemas/`: a JSON Schema for each kind of data file.
- `fonts/`: fonts the books ship themselves: the theme's text and display fonts, and the cipher fonts.
- `assets/`: shared images: the logo (the PDF covers, and the site's sidebar, landing page and favicon).

Styling belongs here, not in the books' chapters.
