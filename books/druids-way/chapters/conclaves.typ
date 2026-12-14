#import "/books/lib/components.typ": titled-table
#import "/books/lib/markdown.typ": prose
#import "/books/lib/refs.typ": xref

= Appendix One: Conclaves

#prose(read("../text/conclaves.md"))

// Each Conclave: its description (text/conclaves/) and its evocation list
// (data/conclaves/).
#for (name, title) in (
  ("beast_within", "Beast Within"),
  ("wardens_of_the_seasons", "Wardens of the Seasons"),
  ("custodians_of_the_horned_man", "Custodians of the Horned Man"),
  ("harbingers_of_the_dawn", "Harbingers of the Dawn"),
  ("blood_sacrificed", "The Blood Sacrificed"),
  ("protectors", "The Protectors"),
  ("imperial_nature", "Imperial Nature"),
  // Not in the source: from the Guild Directory (#345, review on #370).
  ("verdant_grove", "The Verdant Grove"),
  ("unending_web", "The Unending Web"),
) [
  == #title

  #prose(read("../text/conclaves/" + name + ".md"))

  #titled-table(yaml("../data/conclaves/" + name + ".yaml"))
]

// Not in the source: the fan 17.0 edition lists it among the Conclaves
// (#522). The Guild Directory holds its text.
== The Eternal Earth

A sect open to members of any EP wielding class: see #xref("guild-directory:the-eternal-earth")[The Eternal Earth] in the Guild Directory.
