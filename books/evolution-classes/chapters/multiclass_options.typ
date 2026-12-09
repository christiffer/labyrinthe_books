#import "/books/lib/components.typ": class-entry
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose

= Multi-Class Options

#prose(read("../text/multiclass_options.md"))

// Every class in data/multiclass_options/, in the order of its _order.yaml.
#each-file(
  yaml("../data/_files.yaml"),
  "multiclass_options",
  class-entry,
  separator: pagebreak(),
)
