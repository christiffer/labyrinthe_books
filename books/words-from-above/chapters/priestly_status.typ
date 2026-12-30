#import "/books/lib/components.typ": status-entry
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose

= Priestly Status

#prose(read("../text/priestly_status.md"))

// Every status in data/status/, in the order of its _order.yaml.
#each-file(yaml("../data/_files.yaml"), "status", status-entry)
