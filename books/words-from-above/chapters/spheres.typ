#import "/books/lib/components.typ": titled-table
#import "/books/lib/data.typ": each-file
#import "/books/lib/markdown.typ": prose

= Appendix II: Spheres

// One (data folder, heading) pair per sphere, in the source's order. Each folder
// in data/spheres/ holds that sphere's tables (Universal, Minor, Major).
#let spheres = (
  ("balance", "Balance"),
  ("benediction", "Benediction"),
  ("causing", "Causing"),
  ("communication", "Communication"),
  ("control_undead", "Control (Undead)"),
  ("dismissal", "Dismissal"),
  ("dominion", "Dominion"),
  ("force", "Force"),
  ("healing", "Healing"),
  ("necromancy", "Necromancy"),
  ("shamanic", "Shamanic"),
  ("universal", "Universal"),
  ("warding", "Warding"),
  ("wayfinder", "Wayfinder"),
  ("evil_witchcraft", "Evil Witchcraft"),
  ("goodly_witchcraft", "Goodly Witchcraft"),
)

#for (folder, name) in spheres {
  if folder == "wayfinder" {
    // Its own label: "wayfinder" is also the title of the sphere's table.
    [#heading(level: 2)[#name]<wayfinder-sphere>]
    prose(
      "The Wayfinder sphere is only available to the [Wayfinder](#at-the-sharp-end:wayfinder) class from *At the Sharp End*.",
    )
  } else {
    heading(level: 2)[#name]
  }
  each-file(yaml("../data/_files.yaml"), "spheres/" + folder, titled-table)
}
