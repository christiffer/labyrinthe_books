#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file
#let files = yaml("../../data/_files.yaml")

=== Grey Spells (Twilight Magic) Spells

#each-file(files, "spells/grey", power-entry.with(heading-level: 4))

=== Black (Darkness Magic) Spells

#each-file(files, "spells/black", power-entry.with(heading-level: 4))

=== Blue (Air Magic) Spells

#each-file(files, "spells/blue", power-entry.with(heading-level: 4))
