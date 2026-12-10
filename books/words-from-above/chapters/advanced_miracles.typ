#import "/books/lib/markdown.typ": prose
#import "miracle_list.typ": miracles

// The source numbers a miracle's lists 1), 2) …, and the lists inside them a), b) ….
#set enum(numbering: "1)a)")

= Advanced Miracles

#prose(read("../text/advanced_miracles.md"))

#let advanced = "Advanced Miracles"
#miracles("advanced", "good", "Goodly", label: advanced)
#miracles("advanced", "neutral", "Neutral", label: advanced)
#miracles("advanced", "evil", "Evil", label: advanced)
