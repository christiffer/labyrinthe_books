#import "/books/lib/components.typ": titled-table
#import "/books/lib/data.typ": each-file

= Evocations and Relevant Fields

Below is a complete list of all evocations, and what fields they fall within.

#each-file(yaml("../data/_files.yaml"), "evocation_fields", titled-table)
