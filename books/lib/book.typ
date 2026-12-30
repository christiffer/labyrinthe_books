// Shared template for every Labyrinthe rulebook.
//
// A book is a folder books/<book>/ with a book.yaml (title, cover, chapter
// order) and a main.typ that renders it as a PDF:
//   #import "/books/lib/book.typ": book-pdf
//   #book-pdf("evolution-classes")
// The web site (books/site.typ) reads the same book.yaml through load-book().
//
// `book` sets up the page, the text, the cover page, the heading styles and the
// table of contents, as a show rule over the book's body.
#import "index.typ": make-index
#import "changes.typ": change-bars, changes-summary, show-changes
#import "refs.typ": book-chapter
#import "theme.typ"

#let book(
  title: none,
  // Cover art, as content (e.g. `image("assets/cover.jpeg")`), so its path
  // resolves relative to the book rather than this file.
  cover: none,
  // The cover art as the first page's full-page background, under the logo
  // and title (as Cities and Wilds prints its map), rather than above them.
  cover-background: false,
  version: sys.inputs.at("version", default: "0.0.1"),
  date: sys.inputs.at("date", default: "Jan 0000"),
  // The version a changes PDF compares with (scripts/changes.sh), or none.
  changes: sys.inputs.at("changes", default: none),
  body,
) = {
  set document(title: title)

  set page(
    paper: "a4",
    background: if cover != none and cover-background {
      context if counter(page).get().first() == 1 {
        set image(width: 100%, height: 100%, fit: "cover")
        cover
      }
    },
    header: context {
      if counter(page).get().first() > 1 {
        set text(10pt, fill: theme.muted)
        align(right, smallcaps(title))
      }
    },
    footer: context {
      if counter(page).get().first() > 1 {
        align(center, counter(page).display())
      }
    },
  )
  // A changes PDF: marked text in red, a bar in the margin beside each change.
  set page(foreground: change-bars()) if changes != none
  show: it => if changes != none { show-changes(it) } else { it }
  show outline: it => if changes != none {
    show-changes(it, track: false)
  } else { it }

  set par(
    justify: false,
    linebreaks: "optimized",
  )

  set text(
    font: theme.body-font,
    fill: theme.ink,
    size: 12pt,
  )
  set table(stroke: 0.6pt + theme.rule)

  // Cover page: the art fills the page above the logo and title, at most 90%
  // of its width, in its own proportions. Under it "Labyrinthe" and the title
  // in red, as Cities and Wilds prints them, then the edition. With
  // `cover-background`, the art is the page's background instead (above), and
  // the logo (without its white ground) and the title sit in its middle.
  if cover != none and not cover-background {
    set image(width: 100%, height: 100%, fit: "contain")
    align(center, block(width: 90%, height: 1fr, cover))
  }
  if cover-background { v(1fr) }
  align(center, image(
    if cover-background { "assets/labyrinthe.png" } else {
      "assets/labyrinthe.jpeg"
    },
    width: 15%,
  ))
  align(center, par(leading: 0.5em, [
    #text(36pt, theme.display[Labyrinthe])
    #linebreak()
    #text(18pt, fill: theme.accent, upper(title))
  ]))
  align(center, par([
    #set text(11pt, fill: theme.muted)
    Edition #version · #date
    #linebreak()
    © The Labyrinthe Club Ltd.
  ]))
  if cover-background { v(1fr) }
  if changes != none {
    pagebreak()
    changes-summary(changes)
  }

  // Heading styles: each level distinct, getting smaller and less formal,
  // in the Cities and Wilds style (theme.typ).
  //   1 chapter: the display face, large, red, centred
  //   2 entry (a race, a class, a status): the display face, red, centred
  //   3 section within an entry: small caps, red, centred
  //   4 sub-section: bold italic, red, left
  //   5+ minor heading: italic, left
  let heading-style(
    size,
    weight: "bold",
    style: "normal",
    caps: false,
    display: false,
    fill: theme.accent,
    centred: true,
  ) = it => block(
    width: 100%,
    above: 1.4em,
    below: 0.8em,
    sticky: true,
  )[
    #set align(if centred { center } else { left })
    #set text(size, weight: weight, style: style, fill: fill)
    #if display { theme.display(it.body) } else if caps {
      smallcaps(it.body)
    } else { it.body }
  ]
  show heading.where(level: 1): heading-style(26pt, display: true)
  show heading.where(level: 2): heading-style(19pt, display: true)
  show heading.where(level: 3): heading-style(
    14pt,
    weight: "regular",
    caps: true,
  )
  show heading.where(level: 4): heading-style(
    12pt,
    style: "italic",
    centred: false,
  )
  show heading: it => if it.level >= 5 {
    heading-style(
      11.5pt,
      weight: "regular",
      style: "italic",
      fill: theme.ink,
      centred: false,
    )(it)
  } else { it }

  // Contents: chapters in red, as Cities and Wilds lists them.
  show outline.entry.where(level: 1): set text(fill: theme.accent)
  show outline.entry.where(level: 1): set block(above: 1em)

  pagebreak()

  outline(
    title: "Table of Contents",
    depth: 3,
  )

  pagebreak()

  body
}

// The book's index chapter, built from every `index[...]` entry in the book.
// In a changes PDF its entries show changes without margin bars of their own.
#let book-index() = [
  = Index
  #show: it => if sys.inputs.at("changes", default: none) != none {
    show-changes(it, track: false)
  } else { it }
  #columns(1)[#make-index(
    title: none,
    use-bang-grouping: true,
    outlined: true,
  )]
]

// A book's metadata and chapters, from books/<name>/book.yaml:
// `(name, title, cover, cover-background, chapters: ((name, body), ..))`.
// `cover` is the image's root-relative path. A chapter's body is its chapters/<name>.typ, and the
// chapter "index" is book-index(). Each chapter's headings are reference
// targets (refs.typ).
#let load-book(name) = {
  let dir = "/books/" + name + "/"
  let meta = yaml(dir + "book.yaml")
  (
    name: name,
    title: meta.title,
    cover: dir + meta.cover,
    cover-background: meta.at("cover_background", default: false),
    chapters: meta.chapters.map(chapter => (
      name: chapter,
      body: book-chapter(
        name,
        chapter: chapter,
        if chapter == "index" { book-index() } else {
          include dir + "chapters/" + chapter + ".typ"
        },
      ),
    )),
  )
}

// The PDF of books/<name>/: the cover, contents and chapters, each chapter
// starting on a new page.
#let book-pdf(name) = {
  let b = load-book(name)
  show: book.with(
    title: b.title,
    cover: image(b.cover),
    cover-background: b.cover-background,
  )
  b.chapters.map(chapter => chapter.body).join(pagebreak())
}
