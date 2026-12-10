#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose

= Advanced Evocations

#prose(read("../../text/advanced_evocations.md"))

// Every evocation in data/evocations/advanced/part_1/, in the order of its _order.yaml.
#each-file(
  yaml("../../data/_files.yaml"),
  "evocations/advanced/part_1",
  power-entry,
)
