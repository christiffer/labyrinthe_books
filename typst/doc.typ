#let document(title, body) = {
  // Set the page properties.
  set page(
    paper: "a4",
    header: align(right + horizon, title),
  )

  // Set the paragraph and text properties.
  set par(justify: true)
  set text(
    font: "Times New Roman",
    size: 12pt,
  )

  // Center the title on the first page.
  align(center, text(17pt)[*#title*])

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

  // Display the document's body.
  body
}
