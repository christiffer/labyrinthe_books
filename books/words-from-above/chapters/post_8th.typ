#import "/books/lib/components.typ": ability-table, power-entry, titled-table
#import "/books/lib/data.typ": data-files, each-file, load-data
#import "/books/lib/markdown.typ": prose

= Priestly Post 8th Abilities

#prose(read("../text/post_8th.md"))

#let files = yaml("../data/_files.yaml")
#let abilities(n) = ability-table(
  data-files(files, "post_8th/table_" + str(n)).map(load-data),
  n,
)

// Table 1 opens with the innate miracles and the miracle trees.
== Table 1 (0pts)

#power-entry(
  yaml("../data/post_8th/priestly_innate_miracles.yaml"),
  heading-level: 3,
)
// The trees are five columns wide: smaller text so "COMMUNICATION" fits, and
// each table kept on one page, as printed.
#[
  #set text(size: 0.8em)
  #set table(inset: (x: 3pt, y: 4pt))
  #show table: it => block(breakable: false, it)
  #each-file(files, "post_8th/miracle_trees", titled-table)
]
#prose(read("../text/miracle_trees.md"))
#abilities(1)

// The other tables: their number and points, and their folder in
// data/post_8th/ (one file per ability, in the order of its _order.yaml).
#for (n, points) in (
  (2, "201pts"),
  (3, "251pts"),
  (4, "276pts"),
  (5, "451pts"),
  (6, "601pts"),
  (7, "651pts"),
  (8, "1,001pts"),
  (9, "1,501pts"),
  (10, "3,001pts"),
  (11, "5,251pts"),
  (12, "7,501pts"),
) [
  == Table #n (#points)
  #abilities(n)
]
