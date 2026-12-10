#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file

// Advanced evocations, PDF pages 42–44 (#47): every file in
// data/evocations/advanced/part_5/, in the order of its _order.yaml.
#each-file(
  yaml("../../data/_files.yaml"),
  "evocations/advanced/part_5",
  power-entry,
)
