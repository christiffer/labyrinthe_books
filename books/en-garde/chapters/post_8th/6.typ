#import "/books/lib/components.typ": ability-table
#import "/books/lib/data.typ": data-files, load-data
#let files = yaml("../../data/_files.yaml")
#let abilities(n) = ability-table(
  data-files(files, "post_8th/table_" + str(n)).map(load-data),
  n,
)

== Table 11 (5251pts)

#abilities(11)

== Table 12 (7501pts)

#abilities(12)
