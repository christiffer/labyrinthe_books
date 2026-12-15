#import "/books/lib/components.typ": ability-table
#import "/books/lib/data.typ": data-files, load-data

= Post-8th Abilities

These abilities are available to “All” – which means any Neuronic Class, and “Racial” which means a Neuronic Race with a Neuronic Buy As, e.g. Silver Folk. No other race, even one with neuronics, may purchase these without an appropriate non-standard ability stating that they can.

A cost marked with an asterisk (e.g. 25pts\*) means the ability can be purchased any number of times.

// Each table as printed: its number and points, and its folder in
// data/post_8th/ (one file per ability, in the order of its _order.yaml).
#let files = yaml("../data/_files.yaml")
#for (table, points) in (
  (1, "0pts"),
  (5, "451pts"),
  (6, "601pts"),
  (7, "651pts"),
  (8, "1001pts"),
  (9, "1501pts"),
  (10, "3001pts"),
  (11, "5251pts"),
) [
  == Table #table (#points)
  #ability-table(
    data-files(files, "post_8th/table_" + str(table)).map(load-data),
    table,
  )
]
