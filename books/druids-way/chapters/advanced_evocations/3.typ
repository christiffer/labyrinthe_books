#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file

// Advanced evocations, part 3 (PDF pages 31–35): every file in
// data/evocations/advanced/part_3/, in the order of its _order.yaml.
#each-file(
  yaml("../../data/_files.yaml"),
  "evocations/advanced/part_3",
  power-entry,
)
