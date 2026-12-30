#import "/books/lib/components.typ": status-entry
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose

= Scout Status

#prose(read("../text/status.md"))

#each-file(yaml("../data/_files.yaml"), "status", status-entry)
