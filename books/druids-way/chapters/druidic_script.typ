#import "/books/lib/components.typ": cipher-table

= Appendix Three: Druidic Script

The knowledge that Druids hold is passed on through oral tradition, often stories and legends recall great Druidic tales, the lesson learnt and the power awakened. Druidical script does however exist, though little survives into the 3#super[rd] Age. It takes the form of Ogham -- a series of horizontal and vertical marks. Various internet sites have downloadable fonts available.

Capital letters are represented by turning the letter through ninety degrees but these are often not used.

// The source's PDF prints its Ogham in a plain font (the Ogham font wasn't
// embedded). Its tables leave J, K, V, W and X blank, the letters the
// Beth-Luis-Fearn font (books/lib/fonts/) has no glyph for, so this is that
// font (#47).
#let font = "Beth-Luis-Fearn"
#let ogham(t) = {
  let t = text(font: font, fallback: false, t)
  context if target() == "html" { html.frame(t) } else { t }
}

#cipher-table(font, blank: "JKVWX")

#cipher-table(font, letters: "abcdefghijklmnopqrstuvwxyz", blank: "jkvwx")

‘The Horned Man’ would be #ogham[The Horned Man] with capitals or #ogham[the horned man] without.

Likewise ‘Powers of Nature’ is rendered as #ogham[Powers of Nature] with capitals and #ogham[powers of nature] without.
