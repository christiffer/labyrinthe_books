#import "/books/lib/components.typ": power-entry, titled-table
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose
#let files = yaml("../../data/_files.yaml")

= New Colours of Magic

#prose(read("../../text/new_colours_1_intro.md"))

#titled-table(yaml("../../data/new_colours/colour_alignments.yaml"))

#prose(read("../../text/new_colours_1_after_table.md"))

== Sources of New Power

#prose(read("../../text/new_colours_1_sources.md"))

#titled-table(yaml("../../data/new_colours/drakes.yaml"))

== Bronze Magic

#each-file(files, "spells/bronze", power-entry.with(heading-level: 3))

== Ebony Magic

#each-file(files, "spells/ebony", power-entry.with(heading-level: 3))

== Gold Magic

#each-file(files, "spells/gold", power-entry.with(heading-level: 3))
