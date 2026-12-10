#import "/books/lib/components.typ": class-entry
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose

= Neuronic Classes

#prose(read("../text/classes.md"))

#pagebreak()

// Every class in data/classes/, in the order of its _order.yaml.
#each-file(
  yaml("../data/_files.yaml"),
  "classes",
  class-entry,
  separator: pagebreak(),
)
