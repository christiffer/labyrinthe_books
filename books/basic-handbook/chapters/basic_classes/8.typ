#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose
#let files = yaml("../../data/_files.yaml")

=== 1st Level Priestly Miracles

#prose(read("../../text/basic_classes/8.md"))

#each-file(files, "miracles/1", power-entry.with(heading-level: 4))

=== 2nd Level Priestly Miracles

#each-file(files, "miracles/2", power-entry.with(heading-level: 4))
