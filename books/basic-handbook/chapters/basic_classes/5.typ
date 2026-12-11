#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file
#let files = yaml("../../data/_files.yaml")

=== Brown (Earth Magic) Spells

#each-file(files, "spells/brown", power-entry.with(heading-level: 4))

=== Green (Water Magic) Spells

#each-file(files, "spells/green", power-entry.with(heading-level: 4))
