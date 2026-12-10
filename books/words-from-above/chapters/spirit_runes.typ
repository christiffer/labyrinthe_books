#import "/books/lib/components.typ": cipher-row, cipher-table
#import "/books/lib/markdown.typ": prose

// The runes are the "Spirit Runes" font (books/lib/fonts/), in which TH, NG
// and CH are typed "[", "}" and "]".
= Spirit Runes

#cipher-table("Spirit Runes")

#cipher-row("Spirit Runes", (("TH is", "["), ("NG is", "}"), ("CH is", "]")))

#prose(read("../text/spirit_runes.md"))

#cipher-row("Spirit Runes", "1234567890".clusters().map(n => (n, n)))
