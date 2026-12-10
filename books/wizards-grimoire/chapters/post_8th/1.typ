#import "/books/lib/components.typ": power-entry
#import "/books/lib/markdown.typ": prose
#import "/books/lib/data.typ": each-file
#let files = yaml("../../data/_files.yaml")

= Wizardly Post 8th Abilities

#prose(read("../../text/post_8th_1.md"))

== Table 1

#prose(read("../../text/post_8th_1_table_1.md"))

#each-file(files, "post_8th/table_1", power-entry.with(heading-level: 3))

== Table 2

_*\[200pts Post 8th Level\]*_

#each-file(files, "post_8th/table_2", power-entry.with(heading-level: 3))

== Table 3

_*\[250pts Post 8th Level\]*_

#each-file(files, "post_8th/table_3", power-entry.with(heading-level: 3))

== Table 4

_*\[275pts Post 8th Level\]*_

#each-file(files, "post_8th/table_4", power-entry.with(heading-level: 3))
