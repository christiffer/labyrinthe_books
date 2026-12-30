#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file
#let files = yaml("../../data/_files.yaml")

== Green Magic

#each-file(files, "grimoire/green", power-entry.with(heading-level: 3))

== Grey Magic

#each-file(files, "grimoire/grey", power-entry.with(heading-level: 3))

== Ivory Magic

#each-file(files, "grimoire/ivory", power-entry.with(heading-level: 3))

== Jade Magic

#each-file(files, "grimoire/jade", power-entry.with(heading-level: 3))

== Onyx Magic

#each-file(files, "grimoire/onyx", power-entry.with(heading-level: 3))
