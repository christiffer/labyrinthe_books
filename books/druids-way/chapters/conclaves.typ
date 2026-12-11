#import "/books/lib/components.typ": titled-table
#import "/books/lib/markdown.typ": prose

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
