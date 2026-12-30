#import "/books/lib/components.typ": status-entry
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose

= Warrior Status

#prose(read("../text/status.md"))

// Every status in data/status/, in the order of its _order.yaml.
#each-file(yaml("../data/_files.yaml"), "status", status-entry)
