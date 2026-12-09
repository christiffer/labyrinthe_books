#import "/books/lib/components.typ": race-entry
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose

#let files = yaml("../data/_files.yaml")

= The Children of Magic

#prose(read("../text/children_of_magic.md"))

== Elves

#prose(read("../text/elves.md"))

// Every elf in data/races/elves/, in the order of its _order.yaml.
#each-file(files, "races/elves", d => race-entry(d, heading-level: 3))

== Draves

#prose(read("../text/draves.md"))

#each-file(files, "races/draves", d => race-entry(d, heading-level: 3))

#race-entry(yaml("../data/races/faeries/faeries.yaml"))

#race-entry(yaml("../data/shared/half_elves_and_draves.yaml"))
