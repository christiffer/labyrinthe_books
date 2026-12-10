#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file
#let files = yaml("../../data/_files.yaml")

== Red Magic

#each-file(files, "grimoire/red", power-entry.with(heading-level: 3))

== Silver Magic

#each-file(files, "grimoire/silver", power-entry.with(heading-level: 3))

== White Magic

#each-file(files, "grimoire/white", power-entry.with(heading-level: 3))
