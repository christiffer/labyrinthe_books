#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose
#let files = yaml("../../data/_files.yaml")

=== 6th Level Priestly Miracles

#each-file(files, "miracles/6", power-entry.with(heading-level: 4))

=== 7th Level Priestly Miracles

#prose(read("../../text/basic_classes/12.md"))

#each-file(files, "miracles/7", power-entry.with(heading-level: 4))
