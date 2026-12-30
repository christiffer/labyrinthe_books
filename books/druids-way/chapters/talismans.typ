#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose

= Druidic Talismans

#prose(read("../text/talismans.md"))

// Every talisman in data/talismans/, in the order of its _order.yaml.
#each-file(yaml("../data/_files.yaml"), "talismans", power-entry)
