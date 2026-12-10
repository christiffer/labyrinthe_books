#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file
#let files = yaml("../../data/_files.yaml")

== Bronze Magic

#each-file(files, "grimoire/bronze", power-entry.with(heading-level: 3))

== Brown Magic

#each-file(files, "grimoire/brown", power-entry.with(heading-level: 3))

== Ebony Magic

#each-file(files, "grimoire/ebony", power-entry.with(heading-level: 3))

== Gold Magic

#each-file(files, "grimoire/gold", power-entry.with(heading-level: 3))
