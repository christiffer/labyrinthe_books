// Shared template for every Labyrinthe rulebook.
//
// In a book's main.typ:
//   #import "/books/lib/book.typ": book, book-index
//   #show: book.with(title: [Evolution (Classes)], cover: image("assets/cover.jpeg"))
//
// It sets up the page, the text, the cover page, the heading styles and the
// table of contents. Everything after the `#show` line is the book's body.
#import "index.typ": make-index

#let book(
  title: none,
  // Cover art, as content (e.g. `image("assets/cover.jpeg")`), so its path
  // resolves relative to the book rather than this file. Shown at 90% width.
  cover: none,
  version: sys.inputs.at("version", default: "0.0.1"),
  date: sys.inputs.at("date", default: "Jan 0000"),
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

  set par(
    justify: false,
    linebreaks: "optimized",
  )

  set text(
    font: "Liberation Serif",
    size: 12pt,
  )

  // Cover page.
  if cover != none {
    set image(width: 90%)
    align(center, cover)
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
#let book-index() = [
  = Index
  #columns(1)[#make-index(
    title: none,
    use-bang-grouping: true,
    outlined: true,
  )]
]
