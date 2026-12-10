#import "/books/lib/components.typ": cipher-row, cipher-table
#import "/books/lib/markdown.typ": prose

// The source prints its alphabets as pictures of tables, two scripts to a
// table: Mana Glyphs and Spirit Runes (PDF p76), Ogham and Scratching Tongue
// (p77), Ancient and Arcaad (p78). Only Spirit Runes and Scratching Tongue
// ("Theban") have a font in books/lib/fonts/, so only they are shown.
// In the "Spirit Runes" font TH, NG and CH are typed "[", "}" and "]".
= Appendix Three: Languages

#prose(read("../text/languages.md"))

// TODO: no "Mana Glyphs" font yet. Its chart goes here:
// == Mana Glyphs
// #cipher-table("Mana Glyphs")

== Spirit Runes

#cipher-table("Spirit Runes")

// TODO: no "Ogham" font yet. Its chart goes here:
// == Ogham
// #cipher-table("Ogham")

== Scratching Tongue

#cipher-table("Theban")

// TODO: no "Ancient" or "Arcaad" font yet. Their charts go here:
// == Ancient
// #cipher-table("Ancient")
// == Arcaad
// #cipher-table("Arcaad")

== Language Notes

#prose(read("../text/languages_notes.md"))

=== Mana Glyphs

// TODO: no "Mana Glyphs" font yet. The source has "TH is" and its glyph here
// (typed "T" in the font):
// #cipher-row("Mana Glyphs", (("TH is", "T"),))

#prose(read("../text/languages_mana_glyphs.md"))

// TODO: no "Mana Glyphs" font yet. The source has "A is", "E is" and "I is"
// here, each with its dots (typed "A", "E", "I" in the font):
// #cipher-row("Mana Glyphs", (("A is", "A"), ("E is", "E"), ("I is", "I")))

=== Spirit Runes

#cipher-row("Spirit Runes", (("TH is", "["), ("NG is", "}"), ("CH is", "]")))

#prose(read("../text/languages_spirit_runes.md"))

#cipher-row("Spirit Runes", "1234567890".clusters().map(n => (n, n)))
