#import "/books/lib/components.typ": class-entry, titled-table
#import "/books/lib/markdown.typ": prose

// The prose (text/intro_*.md) and tables (data/classes/) interleave in the
// source's order.
#let data-table(name) = titled-table(yaml("../data/classes/" + name + ".yaml"))

= Introduction

#prose(read("../text/intro_basic.md"))
#data-table("magic_colours")

// The class's own table is in its class file, and its text, with a table
// between, is passed as the entry's body.
#class-entry(yaml("../data/classes/wizard.yaml"), body: {
  prose(read("../text/intro_wizard.md"))
  data-table("spell_casting_damage")
  prose(read("../text/intro_casting.md"))
})

#class-entry(yaml("../data/classes/warlock.yaml"), body: {
  prose(read("../text/intro_warlock.md"))
  data-table("warlock_specialists")
  prose(read("../text/intro_warlock_skills.md"))
})

#prose(read("../text/intro_general.md"))
#data-table("stackable_glyphs")
#prose(read("../text/intro_stackable.md"))
#data-table("opposites")
#prose(read("../text/intro_rules.md"))
