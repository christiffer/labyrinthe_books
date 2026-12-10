#import "/books/lib/components.typ": titled-table
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose
#let files = yaml("../../data/_files.yaml")

= Specialist Scout Skills

#prose(read("../../text/skills_specialist.md"))

= Skill Availabilities by Class

#prose(read("../../text/skills_availability.md"))

#each-file(files, "skills", titled-table)

#prose(read("../../text/skills_availability_end.md"))
