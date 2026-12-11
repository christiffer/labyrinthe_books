#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file
#let files = yaml("../../data/_files.yaml")

=== 4th Level Priestly Miracles

#each-file(files, "miracles/4", power-entry.with(heading-level: 4))
