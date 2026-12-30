#import "/books/lib/refs.typ": shared-from, xref
#import "/books/lib/components.typ": class-entry, titled-table
#import "/books/lib/markdown.typ": prose

// Each class is a class file in data/advanced_classes/. What follows its table in
// the source, the prose in text/advanced_wizardry<part>.md and its other tables,
// is passed as the entry's body.
#let part(name) = prose(read("../text/advanced_wizardry" + name + ".md"))
#let class-table(name) = titled-table(yaml(
  "../data/advanced_classes/" + name + ".yaml",
))

= Advanced Wizardry

#part("")

#class-entry(yaml("../data/advanced_classes/elysian_vivomancer.yaml"), body: {
  part("_vivomancer_2")
})

#class-entry(yaml("../data/advanced_classes/high_wizard.yaml"), body: {
  part("_high_wizard")
})

== Power Master

#part("_power_master")

== Power Warrior

#part("_power_warrior")

// One Rogue class: At the Sharp End's entry, shared rather than copied.
#shared-from("/books/at-the-sharp-end/data/classes/rogue.yaml", after: 1)
#class-entry(yaml("/books/at-the-sharp-end/data/classes/rogue.yaml"))

Magical creatures that are Rogues have further racial bonuses: see #xref("at-the-sharp-end:racial-modifiers")[Racial Modifiers] in _At the Sharp End_.

#class-entry(yaml("../data/advanced_classes/sorcerer.yaml"), body: {
  part("_sorcerer_2")
  class-table("sorcerer_glyph_list")
  part("_sorcerer_3")
})

#class-entry(yaml("../data/advanced_classes/vochstelen.yaml"), body: {
  part("_vochstelen_2")
  block(breakable: false, class-table("vochstelen_specialist_skills"))
  part("_vochstelen_3")
})

#class-entry(yaml("../data/advanced_classes/witch_doctor.yaml"), body: {
  part("_witch_doctor")
})
