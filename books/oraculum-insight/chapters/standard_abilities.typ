#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file

= Standard Neuronic Abilities

These are those abilities that can be acquired from the *Active* and *Passive* neuronics trees.

// Every ability in data/abilities/standard/, in the order of its _order.yaml.
#each-file(yaml("../data/_files.yaml"), "abilities/standard", power-entry)
