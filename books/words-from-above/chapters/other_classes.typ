#import "/books/lib/components.typ": power-entry, titled-table
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose

= Other Classes

#prose(read("../text/other_classes.md"))

// The Wayfinder innates table.
#each-file(yaml("../data/_files.yaml"), "wayfinders", titled-table)

#prose(read("../text/wayfinder_miracles.md"))

#each-file(
  yaml("../data/_files.yaml"),
  "wayfinders/miracles",
  power-entry.with(heading-level: 3),
)

== Total Heal Capping

#prose(read("../text/total_heal_capping.md"))
