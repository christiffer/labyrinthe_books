#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file
#let files = yaml("../../data/_files.yaml")

=== 3rd Level Priestly Miracles

#each-file(files, "miracles/3", power-entry.with(heading-level: 4))
