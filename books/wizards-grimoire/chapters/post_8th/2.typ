#import "/books/lib/components.typ": ability-table
#import "/books/lib/data.typ": data-files, load-data
#let files = yaml("../../data/_files.yaml")
#let abilities(n) = ability-table(
  data-files(files, "post_8th/table_" + str(n)).map(load-data),
  n,
)

== Table 5 (451pts)

#abilities(5)

== Table 6 (601pts)

All abilities on this table are 1/day innates. A second innate may be purchased on table 10 for 40pts but only by 1st Class 1st Colour Wizards and Warlocks.

#abilities(6)

== Table 7 (651pts)

#abilities(7)

== Table 8 (1,001pts)

#abilities(8)
