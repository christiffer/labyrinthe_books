#import "/books/lib/components.typ": power-entry
#import "/books/lib/markdown.typ": prose
#import "/books/lib/data.typ": each-file
#let files = yaml("../../data/_files.yaml")

// Recipes are in data/recipes/<difficulty>/<type>/, each folder in the order
// of its _order.yaml.

== Simple Recipes

#prose(read("../../text/potions_simple.md"))

=== Healing

#each-file(files, "recipes/simple/healing", power-entry.with(heading-level: 4))

=== General

#each-file(files, "recipes/simple/general", power-entry.with(heading-level: 4))

=== Poison

#each-file(files, "recipes/simple/poison", power-entry.with(heading-level: 4))
