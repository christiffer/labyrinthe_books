#import "/books/lib/components.typ": class-entry
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose

= Basic Priestly Classes

#prose(read("../text/classes.md"))

// Every class in data/classes/basic/, in the order of its _order.yaml.
#each-file(yaml("../data/_files.yaml"), "classes/basic", class-entry)
