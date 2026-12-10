#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file
#let files = yaml("../../data/_files.yaml")

= Elemental Spells

== Grey (Twilight Magic) Spells

#each-file(files, "spells/grey", power-entry.with(heading-level: 3))
