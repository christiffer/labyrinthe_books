#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file
#let files = yaml("../../data/_files.yaml")

== Table 8 (1000pts)

#each-file(files, "post_8th/table_8", power-entry.with(heading-level: 3))

== Table 9 (1500pts)

#each-file(files, "post_8th/table_9", power-entry.with(heading-level: 3))

== Table 10 (3000pts)

#each-file(files, "post_8th/table_10", power-entry.with(heading-level: 3))

== Table 11 (5250pts)

#each-file(files, "post_8th/table_11", power-entry.with(heading-level: 3))
