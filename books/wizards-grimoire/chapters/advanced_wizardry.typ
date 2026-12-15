#import "/books/lib/refs.typ": shared-from, xref
#import "/books/lib/components.typ": class-entry, titled-table
#import "/books/lib/markdown.typ": prose

// The prose in text/advanced_wizardry<part>.md, and a table in
// data/advanced_classes/, in the source's order.
#let part(name) = prose(read("../text/advanced_wizardry" + name + ".md"))
#let class-table(name) = titled-table(yaml(
  "../data/advanced_classes/" + name + ".yaml",
))

= Advanced Wizardry

#part("")

== Elysian Vivomancer

#part("_vivomancer")
#class-table("elysian_vivomancer")
#part("_vivomancer_2")

== High Wizard

#part("_high_wizard")

== Power Master

#part("_power_master")

== Power Warrior

#part("_power_warrior")

// One Rogue class: At the Sharp End's entry, shared rather than copied.
#shared-from("/books/at-the-sharp-end/data/classes/rogue.yaml", after: 1)
#class-entry(yaml("/books/at-the-sharp-end/data/classes/rogue.yaml"))

Magical creatures that are Rogues have further racial bonuses: see #xref("at-the-sharp-end:racial-modifiers")[Racial Modifiers] in _At the Sharp End_.

== Sorcerer

#part("_sorcerer")
#class-table("sorcerer")
#part("_sorcerer_2")
#class-table("sorcerer_glyph_list")
#part("_sorcerer_3")

== Vochstelen

// Dominion of the Circle also prints the background (#161, #201).
#part("_vochstelen_background")
#part("_vochstelen")
#class-table("vochstelen")
#part("_vochstelen_2")
#class-table("vochstelen_specialist_skills")
#part("_vochstelen_3")

== Witch Doctor

#part("_witch_doctor")
