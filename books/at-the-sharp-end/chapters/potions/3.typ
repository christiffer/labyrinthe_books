#import "/books/lib/components.typ": power-entry
#import "/books/lib/markdown.typ": prose
#import "/books/lib/data.typ": each-file
#let files = yaml("../../data/_files.yaml")

== Average Recipes

#prose(read("../../text/potions_average.md"))

=== Healing

#each-file(files, "recipes/average/healing", power-entry.with(heading-level: 4))

=== Poisons

#each-file(files, "recipes/average/poisons", power-entry.with(heading-level: 4))

=== General

#each-file(files, "recipes/average/general", power-entry.with(heading-level: 4))
