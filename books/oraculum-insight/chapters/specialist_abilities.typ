#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file

= Specialist Neuronic Abilities

These skills are only available to neuronic races or classes, either as one of their 1st to 8th skills or as a post 8th purchase.

// Every ability in data/abilities/specialist/, in the order of its _order.yaml.
#each-file(yaml("../data/_files.yaml"), "abilities/specialist", power-entry)
