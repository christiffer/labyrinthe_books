#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file
#let files = yaml("../../data/_files.yaml")

// Each table's abilities are in data/post_8th/table_<n>/, in the order of its
// _order.yaml.

= Post 8th Abilities

Below are listed various post-8th level abilities for Scout classes which may be bought post-8th. The lists below supersede any previous lists. Some abilities have been removed – others updated.

== Table 1 (0pts)

#each-file(files, "post_8th/table_1", power-entry.with(heading-level: 3))
