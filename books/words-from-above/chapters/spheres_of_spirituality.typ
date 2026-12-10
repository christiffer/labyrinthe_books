#import "/books/lib/components.typ": titled-table
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose

= Spheres of Spirituality

#prose(read("../text/spheres_of_spirituality.md"))

// The Sphere / Type table.
#each-file(yaml("../data/_files.yaml"), "sphere_types", titled-table)

#prose(read("../text/spheres_of_spirituality_after.md"))
