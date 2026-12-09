#import "/books/lib/components.typ": cost-table
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose

= Multi-Class Tables of Costs

#prose(read("../text/costs.md"))

// Every table in data/costs/, in the order given by data/costs/_order.yaml.
#each-file(yaml("../data/_files.yaml"), "costs", cost-table)
