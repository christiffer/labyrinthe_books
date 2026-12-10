#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file

= Post-8th Abilities

These abilities are available to “All” – which means any Neuronic Class, and “Racial” which means a Neuronic Race with a Neuronic Buy As, e.g. Silver Folk. No other race, even one with neuronics, may purchase these without specific written authority.

A cost marked with an asterisk (e.g. 25pts\*) means the ability can be purchased any number of times.

// Each table as printed: its number and points, and its folder in
// data/post_8th/ (one file per ability, in the order of its _order.yaml).
#let files = yaml("../data/_files.yaml")
#for (table, points) in (
  (1, "0pts"),
  (5, "450pts"),
  (6, "600pts"),
  (7, "650pts"),
  (8, "1000pts"),
  (9, "1500pts"),
  (10, "3000pts"),
  (11, "5250pts"),
) [
  == Table #table (#points)
  #each-file(
    files,
    "post_8th/table_" + str(table),
    power-entry.with(
      heading-level: 3,
    ),
  )
]
