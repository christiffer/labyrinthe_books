#import "/books/lib/components.typ": ability-table
#import "/books/lib/data.typ": data-files, load-data
#let files = yaml("../../data/_files.yaml")
#let abilities(n) = ability-table(
  data-files(files, "post_8th/table_" + str(n)).map(load-data),
  n,
)

== Table 2 (200pts)

#abilities(2)

== Table 3 (250pts)

#abilities(3)

== Table 4 (275pts)

#abilities(4)

== Table 5 (450pts)

#abilities(5)
