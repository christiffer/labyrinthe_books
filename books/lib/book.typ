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

#let book(
  title: none,
  // Cover art, as content (e.g. `image("assets/cover.jpeg")`), so its path
  // resolves relative to the book rather than this file.
  cover: none,
  version: sys.inputs.at("version", default: "0.0.1"),
  date: sys.inputs.at("date", default: "Jan 0000"),
  // The version a changes PDF compares with (scripts/changes.sh), or none.
  changes: sys.inputs.at("changes", default: none),
  body,
) = {
  set document(title: title)

  set page(
    paper: "a4",
    header: context {
      if counter(page).get().first() > 1 {
        align(right, title)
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
    font: "Liberation Serif",
    size: 12pt,
  )

  // Cover page: the art fills the page above the logo and title, at most 90%
  // of its width, in its own proportions.
  if cover != none {
    set image(width: 100%, height: 100%, fit: "contain")
    align(center, block(width: 90%, height: 1fr, cover))
  }
  align(center, image("assets/labyrinthe.jpeg", width: 15%))
  text(17pt, weight: "bold", align(center, smallcaps([Labyrinthe])))
  align(center, par([
    #text(13pt)[*#title*]
    #linebreak()
    #text(12pt)[Edition: #version]
    #linebreak()
    #text(12pt)[#date]
    #linebreak()
    #text(12pt)[© The Labyrinthe Club Ltd.]
  ]))
  if changes != none {
    pagebreak()
    changes-summary(changes)
  }

  // Heading styles: each level distinct, getting smaller and less formal.
  //   1 chapter: large bold small caps, centred
  //   2 entry (a race, a class, a status): bold small caps, centred
  //   3 section within an entry: bold italic, centred
  //   4 sub-section: bold italic, left
  //   5+ minor heading: italic, left
  let heading-style(
    size,
    weight: "bold",
    style: "normal",
    caps: false,
    centred: true,
  ) = it => block(
    width: 100%,
    above: 1.4em,
    below: 0.8em,
    sticky: true,
  )[
    #set align(if centred { center } else { left })
    #set text(size, weight: weight, style: style)
    #if caps { smallcaps(it.body) } else { it.body }
  ]
  show heading.where(level: 1): heading-style(17pt, caps: true)
  show heading.where(level: 2): heading-style(14pt, caps: true)
  show heading.where(level: 3): heading-style(12.5pt, style: "italic")
  show heading.where(level: 4): heading-style(
    11.5pt,
    style: "italic",
    centred: false,
  )
  show heading: it => if it.level >= 5 {
    heading-style(11pt, weight: "regular", style: "italic", centred: false)(it)
  } else { it }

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
// `(name, title, cover, chapters: ((name, body), ..))`. `cover` is the image's
// root-relative path. A chapter's body is its chapters/<name>.typ, and the
// chapter "index" is book-index().
#let load-book(name) = {
  let dir = "/books/" + name + "/"
  let meta = yaml(dir + "book.yaml")
  (
    name: name,
    title: meta.title,
    cover: dir + meta.cover,
    chapters: meta.chapters.map(chapter => (
      name: chapter,
      body: if chapter == "index" { book-index() } else {
        include dir + "chapters/" + chapter + ".typ"
      },
    )),
  )
}

// The PDF of books/<name>/: the cover, contents and chapters, each chapter
// starting on a new page.
#let book-pdf(name) = {
  let b = load-book(name)
  show: book.with(title: b.title, cover: image(b.cover))
  b.chapters.map(chapter => chapter.body).join(pagebreak())
}
