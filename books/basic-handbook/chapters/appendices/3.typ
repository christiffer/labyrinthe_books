#import "/books/lib/markdown.typ": prose
#import "/books/lib/components.typ": titled-table

#prose(read("../../text/appendices/3_advanced_1.md"))

// Life Capping, shared with En-Garde's Appendix Two (#161).
#prose(read("../../text/appendices/3_life_capping_1.md"))

#titled-table(yaml("../../data/appendices_3/life_cap.yaml"))

#prose(read("../../text/appendices/3_life_capping_2.md"))

#prose(read("../../text/appendices/3_advanced_2.md"))

// Resistance Levels, shared with En-Garde's Appendix Three (#161).
=== Resistance Levels

#prose(read("../../text/appendices/resistance_levels.md"))

==== Resistance Levels by Rage

#titled-table(yaml("../../data/appendices_3/resistance_levels_by_rage.yaml"))

==== Combining Resistances

#prose(read("../../text/appendices/combining_resistances.md"))

#prose(read("../../text/appendices/3_advanced_3.md"))
