#import "/books/lib/components.typ": titled-table
#import "/books/lib/markdown.typ": prose

= Warrior Specialist Skills <warrior-specialist-skills-chapter>

#prose(read("../text/skills.md"))

== Skill Availabilities by Class

// Fifteen class columns, their names turned on their side as printed.
#[
  #set text(size: 0.8em)
  #set table(inset: (x: 3pt, y: 4pt))
  #titled-table(yaml("../data/skills/availabilities.yaml"))
]
