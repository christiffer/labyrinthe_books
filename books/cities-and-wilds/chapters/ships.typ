#import "/books/lib/components.typ": stat-entry
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose

#let files = yaml("../data/_files.yaml")

= Ships <ships-chapter>

#prose(read("../text/ships.md"))

#each-file(files, "ships", stat-entry.with(heading-level: 2))

== Weaponry

#prose(read("../text/ships_weaponry.md"))

#each-file(files, "weaponry", stat-entry.with(heading-level: 3))

=== Spell Cannons

#each-file(files, "spell_cannons", stat-entry.with(heading-level: 3))
