#import "/books/lib/markdown.typ": prose, prose-from
#import "/books/lib/refs.typ": shared-from
#import "/books/lib/components.typ": titled-table
#import "/books/lib/data.typ": each-file

#let files = yaml("../data/_files.yaml")

= Appendix One: Life Scales

Below you will find the life scale tables for the various race/class combination.

If the life scale for a particular race is not listed then that combination is not standardly permissible.

// Every table in data/life_scales/, in the order of its _order.yaml.
#each-file(files, "life_scales", titled-table)

#pagebreak()

= Appendix Two: Life Caps

// Shared with the Basic Handbook, which owns the rule (#161).
#prose-from("/books/basic-handbook/text/appendices/3_life_capping_1.md")

#shared-from("/books/basic-handbook/data/appendices_3/life_cap.yaml")
#titled-table(yaml("/books/basic-handbook/data/appendices_3/life_cap.yaml"))

#prose-from("/books/basic-handbook/text/appendices/3_life_capping_2.md")

#pagebreak()

= Appendix Three: Damage Reductions and Resistance Levels

// Shared with the Basic Handbook's Advanced Game System, which owns the rules
// (#161).
== Damage Reductions

#prose-from("/books/basic-handbook/text/game_system/damage_reduction_order.md")

#prose-from("/books/basic-handbook/text/appendices/damage_reductions.md")

== Resistance Levels

#prose-from("/books/basic-handbook/text/appendices/resistance_levels.md")

=== Resistance Levels by Rage

#shared-from(
  "/books/basic-handbook/data/appendices_3/resistance_levels_by_rage.yaml",
)
#titled-table(
  yaml(
    "/books/basic-handbook/data/appendices_3/resistance_levels_by_rage.yaml",
  ),
)

=== Combining Resistances

#prose-from("/books/basic-handbook/text/appendices/combining_resistances.md")
