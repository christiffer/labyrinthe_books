#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file
#let files = yaml("../../data/_files.yaml")

== Table 2 (200pts)

#each-file(files, "post_8th/table_2", power-entry.with(heading-level: 3))

== Table 3 (250pts)

#each-file(files, "post_8th/table_3", power-entry.with(heading-level: 3))

== Table 4 (275pts)

#each-file(files, "post_8th/table_4", power-entry.with(heading-level: 3))

== Table 5 (450pts)

#each-file(files, "post_8th/table_5", power-entry.with(heading-level: 3))

== Table 7 (650pts)

#each-file(files, "post_8th/table_7", power-entry.with(heading-level: 3))
