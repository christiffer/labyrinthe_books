#import "/books/lib/components.typ": power-entry
#import "/books/lib/markdown.typ": prose
#import "/books/lib/data.typ": each-file
#let files = yaml("../../data/_files.yaml")

== Difficult Recipes

#prose(read("../../text/potions_difficult.md"))

=== Healing

#each-file(
  files,
  "recipes/difficult/healing",
  power-entry.with(heading-level: 4),
)

=== General

#each-file(
  files,
  "recipes/difficult/general",
  power-entry.with(heading-level: 4),
)

=== Poison

#each-file(
  files,
  "recipes/difficult/poison",
  power-entry.with(heading-level: 4),
)

== Ingredients

#prose(read("../../text/potions_ingredients.md"))

== Open Market

#prose(read("../../text/potions_open_market.md"))
