#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file

// Advanced evocations, part 2 (PDF pages 26–30), in the order of its _order.yaml.
#each-file(
  yaml("../../data/_files.yaml"),
  "evocations/advanced/part_2",
  power-entry,
)
