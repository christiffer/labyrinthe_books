#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file
#let files = yaml("../../data/_files.yaml")

// Each table's abilities are in data/post_8th/table_<n>/, in the order of its
// _order.yaml.

= Post 8th Abilities

Below are listed various post-8th level abilities for Scout classes which may be bought post-8th. The lists below supersede any previous lists. Some abilities have been removed – others updated.

== Table 1 (0pts)

#each-file(files, "post_8th/table_1", power-entry.with(heading-level: 3))

== Table 2 (201pts)

#each-file(files, "post_8th/table_2", power-entry.with(heading-level: 3))

== Table 3 (251pts)

#each-file(files, "post_8th/table_3", power-entry.with(heading-level: 3))

== Table 4 (276pts)

#each-file(files, "post_8th/table_4", power-entry.with(heading-level: 3))

== Table 5 (451pts)

#each-file(files, "post_8th/table_5", power-entry.with(heading-level: 3))

== Table 6 (601pts)

The abilities on this table are all post acquiring a published Tendency – as previously mentioned in this publication.

#each-file(files, "post_8th/table_6", power-entry.with(heading-level: 3))
