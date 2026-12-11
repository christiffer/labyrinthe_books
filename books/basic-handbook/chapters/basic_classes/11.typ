#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file
#let files = yaml("../../data/_files.yaml")

=== 5th Level Priestly Miracles

#each-file(files, "miracles/5", power-entry.with(heading-level: 4))
