#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose
#let files = yaml("../../data/_files.yaml")

// Each table's abilities are in data/post_8th/table_<n>/, in the order of its
// _order.yaml.

= Post 8th Abilities

// Placeholder: the introduction is written by its conversion chunk (#48).

== Table 1 (0pts)

#each-file(files, "post_8th/table_1", power-entry.with(heading-level: 3))
