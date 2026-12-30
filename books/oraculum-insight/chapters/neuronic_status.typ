#import "/books/lib/components.typ": status-entry
#import "/books/lib/data.typ": each-file

= Neuronic Status

The below status represent the natural development of a psychic’s powers. They are available to any first class Neuronic Class (not just those that buy as first class Neuronic Classes) and an individual can only purchase one of them.

// Every status in data/status/, in the order of its _order.yaml.
#each-file(yaml("../data/_files.yaml"), "status", status-entry)
