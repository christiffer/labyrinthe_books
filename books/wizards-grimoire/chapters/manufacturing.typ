#import "/books/lib/components.typ": titled-table
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose

= Magical Manufacturing

== Making Magical Scrolls

#prose(read("../text/manufacturing.md"))

#each-file(yaml("../data/_files.yaml"), "manufacturing", titled-table)

#prose(read("../text/manufacturing_2.md"))
