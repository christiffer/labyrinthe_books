#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file
#let files = yaml("../../data/_files.yaml")

=== Red (Fire Magic) Spells

#each-file(files, "spells/red", power-entry.with(heading-level: 4))

=== White (Light & Cold Magic) Spells

#each-file(files, "spells/white", power-entry.with(heading-level: 4))
