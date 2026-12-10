#import "/books/lib/components.typ": titled-table
#import "/books/lib/markdown.typ": prose

// The prose (text/intro_*.md) and tables (data/classes/) interleave in the
// source's order.
#let data-table(name) = titled-table(yaml("../data/classes/" + name + ".yaml"))

= Introduction

#prose(read("../text/intro_basic.md"))
#data-table("magic_colours")

== Wizard

#data-table("wizard")
#prose(read("../text/intro_wizard.md"))
#data-table("spell_casting_damage")
#prose(read("../text/intro_casting.md"))

== Warlock

#data-table("warlock")
#prose(read("../text/intro_warlock.md"))
#data-table("warlock_specialists")
#prose(read("../text/intro_warlock_skills.md"))
#data-table("stackable_glyphs")
#prose(read("../text/intro_stackable.md"))
#data-table("opposites")
#prose(read("../text/intro_rules.md"))
