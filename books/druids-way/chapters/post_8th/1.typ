#import "/books/lib/components.typ": power-entry
#import "/books/lib/markdown.typ": prose
#import "/books/lib/data.typ": each-file
#let files = yaml("../../data/_files.yaml")

= Post-8th Abilities

#prose(read("../../text/post_8th.md"))

== Table 0

#each-file(files, "post_8th/table_0", power-entry.with(heading-level: 3))

== Table 1 (0pts)

#each-file(files, "post_8th/table_1", power-entry.with(heading-level: 3))
