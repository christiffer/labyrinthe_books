#import "/books/lib/components.typ": cipher-row, cipher-table
#import "/books/lib/markdown.typ": prose

// The source prints its alphabets as pictures of tables, two scripts to a
// table: Mana Glyphs and Spirit Runes (PDF p76), Ogham and Scratching Tongue
// (p77), Ancient and Arcaad (p78). Here each is a cipher-table in its font
// from books/lib/fonts/ (Scratching Tongue's is "Theban").
// In the "Spirit Runes" font TH, NG and CH are typed "[", "}" and "]".
= Appendix Three: Languages

#prose(read("../text/languages.md"))

== Mana Glyphs

#cipher-table("Mana Glyphs", lowercase: true, keys: (Q: "KW", X: "KS"))

== Spirit Runes

#cipher-table("Spirit Runes")

== Ogham

#cipher-table("Ogham", plain: "JKVWX")

== Scratching Tongue

#cipher-table("Theban")

== Ancient

#cipher-table("Ancient")

== Arcaad

#cipher-table("Arcaad")

== Language Notes

#prose(read("../text/languages_notes.md"))

=== Mana Glyphs

// In the "Mana Glyphs" font TH is typed "T", and the vowels' dots "A", "E", "I".
#cipher-row("Mana Glyphs", (("TH is", "T"),))

#prose(read("../text/languages_mana_glyphs.md"))

#cipher-row("Mana Glyphs", (("A is", "A"), ("E is", "E"), ("I is", "I")))

=== Spirit Runes

#cipher-row("Spirit Runes", (("TH is", "["), ("NG is", "}"), ("CH is", "]")))

#prose(read("../text/languages_spirit_runes.md"))

#cipher-row("Spirit Runes", "1234567890".clusters().map(n => (n, n)))
