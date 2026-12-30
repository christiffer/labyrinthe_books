#import "/books/lib/components.typ": titled-table
#import "/books/lib/markdown.typ": prose

// The prose (text/intro*.md) and tables (data/classes/) interleave in the
// source's order.
#let md(name) = prose(read("../text/" + name + ".md"))
#let data-table(name) = titled-table(yaml("../data/classes/" + name + ".yaml"))

= Introduction

#md("intro")

== Druid

#md("intro_druid")
#data-table("druid_life")
#data-table("druid_skills")
#md("intro_druid_armour")

== High Druid

#md("intro_high_druid")
#data-table("high_druid_life")
#data-table("high_druid_skills")
#md("intro_high_druid_armour")

== Forest Guardian

#md("intro_forest_guardian")
#data-table("forest_guardian_life")
#data-table("forest_guardian_skills")
#md("intro_forest_guardian_armour")
