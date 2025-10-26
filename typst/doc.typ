#let document(title, version, date, image-path, body) = {
  // Set the page properties.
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

  // Set the paragraph and text properties.
  set par(
    justify: false,
    linebreaks: "optimized",
  )

  set text(
    font: "Liberation Serif",
    size: 12pt,
  )

  // Center the title on the first page.
  // align(center,text(17pt)[*#title*])
  align(center, image(image-path, width: 90%))
    align(center, image("labyrinthe.jpeg", width: 15%))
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

  // Define how headings should be displayed.
  show heading: it => [
    #set align(center)
    #set text(13pt, weight: "bold")
    #block(smallcaps(it.body))
  ]

  // Define a specific style for level 1 headings.
  show heading.where(level: 1): it => block(width: 100%)[
    #set align(center)
    #set text(17pt, weight: "bold")
    #block(smallcaps(it.body))
  ]

  // Define a specific style for level 6 headings.
  show heading.where(level: 6): it => block(width: 100%)[
    #set align(left)
    #set text(12pt, weight: "medium", style: "italic")
    #block(smallcaps(it.body))
  ]

  // Display the document's body.
  pagebreak()

  body
}
