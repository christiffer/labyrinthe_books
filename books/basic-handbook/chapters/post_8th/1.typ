#import "/books/lib/components.typ": ability-table, titled-table
#import "/books/lib/markdown.typ": prose

#let md(name) = prose(read("../../text/post_8th/" + name + ".md"))
#let tbl(name, title) = ability-table(
  yaml("../../data/post_8th/" + name + ".yaml"),
  title,
)

#md("1")

#titled-table(yaml("../../data/post_8th/1_thresholds.yaml"))

#md("1_after_thresholds")

#tbl("1_general", "General Post 8th Abilities")

#md("1_warrior")

#tbl("1_warrior", "Warrior Post 8th abilities")

#md("1_warrior_note")

#tbl("1_scout", "Scout Post 8th Abilities")

#md("1_wizard")

#tbl("1_wizard", "Wizardly Post 8th Abilities")

#md("1_innate")
