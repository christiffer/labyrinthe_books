#import "/books/lib/markdown.typ": prose
#import "/books/lib/components.typ": stat-entry
#import "/books/lib/data.typ": each-file

#let files = yaml("../data/_files.yaml")
#let building = stat-entry.with(heading-level: 3)

= Buildings

== Level 1 Buildings

#each-file(files, "buildings/level_1", building)

== Level 2 Buildings

Level 2+ Buildings require Plans before they can be built.

#each-file(files, "buildings/level_2", building)

== Restricted Buildings

#prose(read("../text/restricted_buildings.md"))

#each-file(files, "buildings/restricted", building)
