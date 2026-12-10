#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file

// Advanced evocations, part 4 (source pages 36–40), in the order of its _order.yaml.
#each-file(
  yaml("../../data/_files.yaml"),
  "evocations/advanced/part_4",
  power-entry,
)
