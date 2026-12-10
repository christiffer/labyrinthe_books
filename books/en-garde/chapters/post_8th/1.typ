#import "/books/lib/components.typ": ability-table
#import "/books/lib/data.typ": data-files, load-data
#import "/books/lib/markdown.typ": prose
#let files = yaml("../../data/_files.yaml")
#let abilities(n) = ability-table(
  data-files(files, "post_8th/table_" + str(n)).map(load-data),
  n,
)

// Each table's abilities are in data/post_8th/table_<n>/, in the order of its
// _order.yaml.

= Post 8th Abilities

#prose(read("../../text/post_8th.md"))

== Table 1 (0pts)

#abilities(1)
