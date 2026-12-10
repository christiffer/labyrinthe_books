#import "/books/lib/components.typ": titled-table
#import "/books/lib/markdown.typ": prose

= Warrior Specialist Skills

#prose(read("../text/skills.md"))

== Skill Availabilities by Class

// Fifteen class columns: the class names are turned on their side, as
// printed, so the columns of x marks stay narrow (in the PDF only).
#[
  #set text(size: 0.8em)
  #set table(inset: (x: 3pt, y: 4pt))
  #show table.cell.where(y: 0): it => context {
    if it.x == 0 or target() == "html" { it } else {
      rotate(-90deg, reflow: true, it)
    }
  }
  #titled-table(yaml("../data/skills/availabilities.yaml"))
]
