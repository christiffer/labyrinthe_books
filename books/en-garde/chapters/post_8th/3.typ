#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file
#let files = yaml("../../data/_files.yaml")

== Table 7 (650pts)

#each-file(files, "post_8th/table_7", power-entry.with(heading-level: 3))
