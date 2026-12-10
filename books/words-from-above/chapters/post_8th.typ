#import "/books/lib/components.typ": power-entry, titled-table
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose

= Priestly Post 8th Abilities

#prose(read("../text/post_8th.md"))

#let files = yaml("../data/_files.yaml")
#let ability = power-entry.with(heading-level: 3)

// A table's heading and its points, as printed: "Table 1", "[0pts Post 8th Level]".
#let table-heading(n, points) = [
  == Table #n
  #align(center)[\[#points Post 8th Level\]]
]

// Table 1 opens with the innate miracles and the miracle trees.
#table-heading(1, "0pts")
#ability(yaml("../data/post_8th/priestly_innate_miracles.yaml"))
// The trees are five columns wide: smaller text so "COMMUNICATION" fits, and
// each table kept on one page, as printed.
#[
  #set text(size: 0.8em)
  #set table(inset: (x: 3pt, y: 4pt))
  #show table: it => block(breakable: false, it)
  #each-file(files, "post_8th/miracle_trees", titled-table)
]
#prose(read("../text/miracle_trees.md"))
#each-file(files, "post_8th/table_1", ability)

// The other tables: their number and points, and their folder in
// data/post_8th/ (one file per ability, in the order of its _order.yaml).
#for (n, points) in (
  (2, "200pts"),
  (3, "250pts"),
  (4, "275pts"),
  (5, "450pts"),
  (6, "600pts"),
  (7, "650pts"),
  (8, "1,000pts"),
  (9, "1,500pts"),
  (10, "3,000pts"),
  (11, "5,250pts"),
  (12, "7,500pts"),
) {
  // TEMPORARY while the tables are converted: skip a table with no folder yet.
  if "post_8th/table_" + str(n) in files [
    #table-heading(n, points)
    #each-file(files, "post_8th/table_" + str(n), ability)
  ]
}
