#import "doc.typ": document
#import "version.typ": version, date
#import "@preview/in-dexter:0.7.2": *

#document(
  [Evolution (Classes)],
  version,
  date,
  "classes/evolution_classes.jpeg",
  [
    #outline(
      title: "Table of Contents",
      depth: 3
    )

    #pagebreak()

    #include "classes/intro.typ"
    #pagebreak()
    #include "classes/tables.typ"

    #pagebreak()
    #include("classes/multiclass.typ")

    #pagebreak()
    #include("classes/pathing.typ")

    #pagebreak()
    #include("classes/classes.typ")

    #pagebreak()
    #include("classes/costs.typ")

    #pagebreak()
    = Index
    #columns(1)[#make-index(
      title: none,
      use-bang-grouping: true,
      outlined: true

    )]

    #pagebreak()
    #include("classes/acknowledgement.typ")
  ]
)
