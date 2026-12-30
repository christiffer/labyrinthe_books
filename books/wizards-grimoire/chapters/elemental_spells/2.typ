#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file
#let files = yaml("../../data/_files.yaml")

== Black (Darkness Magic) Spells

#each-file(files, "spells/black", power-entry.with(heading-level: 3))

== Blue (Air Magic) Spells

#each-file(files, "spells/blue", power-entry.with(heading-level: 3))
