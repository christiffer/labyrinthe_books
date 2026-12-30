#import "/books/lib/components.typ": stat-entry
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose

#let files = yaml("../data/_files.yaml")
#let troop = stat-entry.with(heading-level: 3)

= Troops

== Military

#each-file(files, "troops/military", troop)

== Scouting

#prose(read("../text/troops_scouting.md"))

#each-file(files, "troops/scouting", troop)

== Naval

#prose(read("../text/troops_naval.md"))

#each-file(files, "troops/naval", troop)
