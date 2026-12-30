#import "/books/lib/components.typ": titled-table
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose

= Priests' Innate Spiritual Abilities

#prose(read("../text/innates.md"))

// The level / innate ability table.
#each-file(yaml("../data/_files.yaml"), "innates", titled-table)

#prose(read("../text/innates_abilities.md"))
