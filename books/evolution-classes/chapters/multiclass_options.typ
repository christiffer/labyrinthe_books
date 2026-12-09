#import "/books/lib/components.typ": class-entry
#import "/books/lib/data.typ": each-file

= Multiclass Options

// Every class in data/multiclass_options/, alphabetically. To add one, add a file there.
#each-file(
  yaml("../data/_files.yaml"),
  "multiclass_options",
  class-entry,
  separator: pagebreak(),
)
