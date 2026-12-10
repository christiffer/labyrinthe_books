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

The maximum permanent or ‘at-will’ tblp value a character may have, including all bonuses from items, guilds, or similar, is determined as below:

Below Table 8: 3/2 x character’s base life.

Below Table 10: 5/3 x character’s base life.

Below Table 11: 2 x character’s base life.

Below Table 12: 7/3 x character’s base life.

Always round down to the nearest whole point.

First Class Warrior Subclasses whose base life at 8th is less than 51 may consider it to be 51 for these calculations. Life gained from another player’s ability, such as a Blessing that grants life, or the Warhaft of the Host ability, can exceed a player’s life cap. Items and guild life however, which are effectively permanent whilst they exist, cannot.

For convenience, below is a table giving maximum tblp values for a range of normal base life values - other values can be calculated as above.

#each-file(files, "life_caps", titled-table)

Characters who are above Table 12 can exceed the fixed limit by 6 tblp per 1000pts above 7500 if their 1st class is a Warrior class, by 4 if a 1st-class Priest, Scout, Druid or Warlock, and by 3 if a 1st-class neuronicist or Wizard.

For these purposes Sorcerers are considered a Wizard class, since Ancient Folk have difficulty acquiring physical toughness.

Power-Mongers and other warrior multi-classes that give no increase in base life are considered for capping to have 41 tblp at sixth (or 47 at eighth) – as if their tblp followed the Battle-Priest life-scale.
