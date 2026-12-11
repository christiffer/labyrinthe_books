#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose
#let files = yaml("../../data/_files.yaml")

=== 8th Level Priestly Miracles

#prose(read("../../text/basic_classes/13.md"))

#each-file(files, "miracles/8", power-entry.with(heading-level: 4))

#prose(read("../../text/basic_classes/13_undead.md"))
