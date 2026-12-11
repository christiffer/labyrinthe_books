#import "/books/lib/markdown.typ": prose
#import "/books/lib/data.typ": each-file
#import "/books/lib/components.typ": levelled-entry

#let files = yaml("../data/_files.yaml")

= Cities, Capital Buildings, and City Councils

#prose(read("../text/capitals.md"))

== City Council Capital Buildings

#each-file(files, "council_buildings", levelled-entry)
