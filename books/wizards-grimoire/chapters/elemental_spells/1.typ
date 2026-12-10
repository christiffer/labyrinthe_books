#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose
#let files = yaml("../../data/_files.yaml")

= Elemental Spells

#prose(read("../../text/elemental_spells_1.md"))

== Grey (Twilight Magic) Spells

#each-file(files, "spells/grey", power-entry.with(heading-level: 3))
