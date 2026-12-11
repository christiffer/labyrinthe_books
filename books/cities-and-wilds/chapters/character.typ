#import "/books/lib/markdown.typ": prose
#import "/books/lib/data.typ": each-file
#import "/books/lib/components.typ": feature-entry

= Your Character

#prose(read("../text/character.md"))

#each-file(yaml("../data/_files.yaml"), "archetypes", feature-entry)
