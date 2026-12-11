#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose
#let files = yaml("../../data/_files.yaml")

== Ivory Magic <ivory-wizards>

#prose(read("../../text/new_colours_2_ivory.md"))

#each-file(files, "spells/ivory", power-entry.with(heading-level: 3))

== Silver Magic

#prose(read("../../text/new_colours_2_silver.md"))

#each-file(files, "spells/silver", power-entry.with(heading-level: 3))

== Jade Magic

#prose(read("../../text/new_colours_2_jade.md"))

#each-file(files, "spells/jade", power-entry.with(heading-level: 3))

== Onyx Magic

#prose(read("../../text/new_colours_2_onyx.md"))

#each-file(files, "spells/onyx", power-entry.with(heading-level: 3))
