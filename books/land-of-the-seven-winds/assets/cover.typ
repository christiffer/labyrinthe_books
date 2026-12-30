// The cover: the source's title page (its title and epigraph) set in type,
// as the scan is too coarse to print. Rendered to cover.svg by
// `scripts/typeset-cover.sh land-of-the-seven-winds`.
//
// The source sets its title in a bold sans and the rest in Celtic display
// faces; Liberation Sans Bold and Uncial Antiqua (books/lib/fonts/) are the
// nearest free ones.

#set page(width: 13cm, height: auto, margin: 0.8cm, fill: none)
#set align(center)
#set par(leading: 0.55em, spacing: 0em)

// The epigraph's small capitals, as printed: capitals larger than the rest.
#let caps(line) = {
  for c in line.clusters() {
    if c != lower(c) { text(size: 1.3em, c) } else { upper(c) }
  }
}

#text(font: "Liberation Sans", weight: "bold", size: 30pt)[
  THE LAND OF THE\
  SEVEN WINDS
]

#v(0.9cm)
#text(font: "Uncial Antiqua", size: 27pt)[
  The Ishmaic\
  Confederacy
]

#v(1.1cm)
#text(font: "Uncial Antiqua", size: 13.5pt)[
  #set par(leading: 0.85em)
  “#caps("We are all of us adrift")\
  #caps("Upon the Winds")\
  #caps("We are all of us dependant")\
  #caps("Upon the Winds")\
  #caps("We are all of us composed")\
  #caps("Of the Winds")\
  #caps("The Winds are life")”

  #v(1cm)
  #caps("Rain, Caliph of the Rain")
]
