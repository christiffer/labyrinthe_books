#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose

= Standard Evocations

#prose(read("../text/standard_evocations.md"))

// Every evocation in data/evocations/standard/, in the order of its _order.yaml.
#each-file(yaml("../data/_files.yaml"), "evocations/standard", power-entry)
