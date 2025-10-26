#import "doc.typ": document
#import "version.typ": version, date
#import "@preview/in-dexter:0.7.2": *

#document(
  [Evolution (Races)],
  version,
  date,
  "labyrinthe.jpeg", // TODO: Add proper races cover image
  [
    #outline(
      title: "Table of Contents",
      depth: 3
    )

    #pagebreak()

    #include "races/intro.typ"
    #pagebreak()

    = Index
    #columns(1)[#make-index(
      title: none,
      use-bang-grouping: true,
      outlined: true
    )]

    #pagebreak()
    #include "races/standard_races.typ"

    #pagebreak()
    #include "races/acknowledgement.typ"
  ]
)
