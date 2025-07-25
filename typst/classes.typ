#import "doc.typ": document
#import "version.typ": version

#document(
  [Evolution (Classes)],
  version,
  "classes/evolution_classes.jpeg",
  [
    #include "classes/intro.typ"
    #include "classes/tables/tables.typ"

    = Multi-Classing Rules

    #include("classes/multiclass.typ")

    == Pathing and Multi-Classing between Priest and Wizard

    #lorem(100)

    == Multiclass Options

    #include("classes/classes/classes.typ")
  ]
)