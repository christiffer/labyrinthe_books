= Mana Glyphs

// The glyphs are images taken from the source rulebook: its letter-to-glyph
// table (A–M and N–Z), and the glyphs for TH and the vowel dots.
#let glyph(name) = box(image(
  "../assets/mana_glyphs/" + name + ".png",
  height: 1.2em,
))

#align(center, grid(
  columns: 2,
  gutter: 2em,
  image("../assets/mana_glyphs/a-m.jpeg", height: 10cm),
  image("../assets/mana_glyphs/n-z.jpeg", height: 10cm),
))

TH is #glyph("th")

Additionally certain vowels that follow a letter can be noted with dots:

A is #glyph("a") \
E is #glyph("e") \
I is #glyph("i")
