#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose
#let files = yaml("../../data/_files.yaml")

== Witch Doctor Magic

#prose(read("../../text/advanced_grimoire_5_witch_doctor.md"))

#each-file(files, "grimoire/witch_doctor", power-entry.with(heading-level: 3))

== Sorcery

#prose(read("../../text/advanced_grimoire_5_sorcery.md"))

#each-file(files, "grimoire/sorcery", power-entry.with(heading-level: 3))
