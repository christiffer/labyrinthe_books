#import "/books/lib/components.typ": status-entry
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose

= Wizardly Status

#prose(read("../text/wizardly_status.md"))

// Every status in data/status/, in the order of its _order.yaml.
#each-file(yaml("../data/_files.yaml"), "status", status-entry)
