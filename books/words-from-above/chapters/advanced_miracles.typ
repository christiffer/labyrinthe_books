#import "/books/lib/markdown.typ": prose
#import "miracle_list.typ": each-file, files, miracles, power-entry

// The source numbers a miracle's lists 1), 2) …, and the lists inside them a), b) ….
#set enum(numbering: "1)a)")

= Advanced Miracles

#prose(read("../text/advanced_miracles.md"))

#let advanced = "Advanced Miracles"
#miracles("advanced", "good", "Goodly", label: advanced)
#miracles("advanced", "neutral", "Neutral", label: advanced)
#miracles(
  "advanced",
  "evil",
  "Evil",
  label: advanced,
  intro: prose(read("../text/advanced_miracles_evil.md")),
)


== Good or Evil Miracles
#prose(read("../text/advanced_miracles_good_or_evil.md"))
#each-file(
  files,
  "miracles/advanced/good_or_evil",
  power-entry.with(heading-level: 3),
)

== Balance (Grey Warden)
#prose(read("../text/advanced_miracles_balance.md"))
#each-file(
  files,
  "miracles/advanced/balance",
  power-entry.with(heading-level: 3),
)

== Shamanic Miracles
#prose(read("../text/advanced_miracles_shamanic.md"))
#each-file(
  files,
  "miracles/advanced/shamanic",
  power-entry.with(heading-level: 3),
)

== Witchcraft
#prose(read("../text/advanced_miracles_witchcraft.md"))

=== Witchcraft ~ Evil
#each-file(
  files,
  "miracles/advanced/witchcraft_evil",
  power-entry.with(heading-level: 4),
)

=== Witchcraft ~ Goodly
#each-file(
  files,
  "miracles/advanced/witchcraft_goodly",
  power-entry.with(heading-level: 4),
)
