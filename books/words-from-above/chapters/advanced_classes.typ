#import "/books/lib/components.typ": class-entry
#import "/books/lib/data.typ": each-file

= Advanced Priestly Classes

// Every class in data/classes/advanced/, in the order of its _order.yaml.
#each-file(yaml("../data/_files.yaml"), "classes/advanced", class-entry)
