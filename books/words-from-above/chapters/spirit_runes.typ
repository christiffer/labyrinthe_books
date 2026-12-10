#import "/books/lib/markdown.typ": prose

// The source prints the Spirit Runes cipher: A–Z beside their runes in two
// halves (A–M, N–Z), "TH is", "NG is" and "CH is" each with a rune, and a row
// of runes under the numbers 1–9, 0. The runes are the "Spirit Runes" font,
// which the build doesn't ship, so they're left out for now. With the font in
// books/lib/fonts/, render them like `cipher-table` in books/lib/components.typ
// (in the font, TH, NG and CH are "[", "}" and "]").
= Spirit Runes

#prose(read("../text/spirit_runes.md"))
