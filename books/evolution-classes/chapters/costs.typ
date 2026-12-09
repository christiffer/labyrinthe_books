#import "/books/lib/components.typ": cost-table
#import "/books/lib/data.typ": each-file

= Multi-Class Tables of Costs

See notes at beginning of book for further clarification.

// Every table in data/costs/, in the order given by data/costs/_order.yaml.
#each-file(yaml("../data/_files.yaml"), "costs", cost-table)
