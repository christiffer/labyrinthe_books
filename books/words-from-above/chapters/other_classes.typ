#import "/books/lib/components.typ": titled-table
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose

= Other Classes

#prose(read("../text/other_classes.md"))

// The Wayfinder innates table.
#each-file(yaml("../data/_files.yaml"), "wayfinders", titled-table)

#prose(read("../text/wayfinder_miracles.md"))

== Total Heal Capping

#prose(read("../text/total_heal_capping.md"))
