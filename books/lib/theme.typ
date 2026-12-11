// The Labyrinthe look, taken from the Cities and Wilds rulebook (#93): its
// red for headings, black text, Alegreya for the text and a condensed display
// face for chapter and entry titles. Every colour and font the books and the
// site use comes from here; site.css repeats the colours as CSS variables.
//
// Cities and Wilds sets its titles in CC Prince of Darkness, a commercial
// font. Germania One (OFL, books/lib/fonts/) is the nearest free face; like the
// original it is set in capitals and small capitals (see `display`).

// Colours.
#let accent = rgb("#951e12") // headings, titles, rules: Cities and Wilds' red
#let ink = rgb("#000000") // body text
#let muted = rgb("#5c5c5c") // edition, running header
#let rule = rgb("#7a7a7a") // table lines
#let head-fill = accent.lighten(88%) // table header rows
// Marked text in a changes PDF (changes.typ). Not red, which is the headings'.
#let change-colour = rgb("#0b5cad")
// Text a source prints in blue to mark it as retained from an older source
// (the Guild Directory's factions), as the source prints it.
#let retained-colour = rgb("#1f5aa6")

// Fonts. Liberation Serif fills in characters Alegreya lacks.
#let body-font = ("Alegreya", "Liberation Serif")
#let display-font = ("Germania One", "Alegreya")

// Text in the display face, its lower-case letters as small capitals.
// Germania One has no small capitals of its own, so they are capitals at
// `ratio` size.
#let display(body, ratio: 0.8) = {
  show regex("\p{Ll}+"): it => text(ratio * 1em, upper(it))
  text(font: display-font, fill: accent, body)
}

// A table's fill: the header row (the first) tinted.
#let header-fill = (_, y) => if y == 0 { head-fill }

// The web site (books/site.typ): the font files it serves from
// books/lib/fonts/, as (family, file, weight, style), and its theme.css, the
// fonts and colours above as CSS for site.css to use. The red is lightened for
// dark mode, where the dark red would be hard to read. With `woff2: true` the
// CSS names each font's WOFF2 copy (Alegreya-Regular.woff2), which
// scripts/site.sh makes from the TTF.
#let web-fonts = (
  ("Alegreya", "Alegreya-Regular.ttf", 400, "normal"),
  ("Alegreya", "Alegreya-Italic.ttf", 400, "italic"),
  ("Alegreya", "Alegreya-Bold.ttf", 700, "normal"),
  ("Alegreya", "Alegreya-BoldItalic.ttf", 700, "italic"),
  ("Germania One", "GermaniaOne-Regular.ttf", 400, "normal"),
)
#let css-family(families) = families.map(f => "\"" + f + "\"").join(", ")
#let theme-css(woff2: false) = {
  let face((family, file, weight, style)) = (
    "@font-face { "
      + (
        "font-family: \"" + family + "\"",
        if woff2 {
          let name = file.replace(regex("\\.ttf$"), ".woff2")
          "src: url(\"fonts/" + name + "\") format(\"woff2\")"
        } else { "src: url(\"fonts/" + file + "\")" },
        "font-weight: " + str(weight),
        "font-style: " + style,
        "font-display: swap",
      ).join("; ")
      + " }"
  )
  (
    "/* Generated from books/lib/theme.typ by books/site.typ. */",
    ..web-fonts.map(face),
    ":root {",
    "  --accent: " + accent.to-hex() + ";",
    "  --accent-dark: " + accent.lighten(45%).to-hex() + ";",
    "  --head-fill: " + head-fill.to-hex() + ";",
    "  --body-font: " + css-family(body-font) + ", Georgia, serif;",
    "  --display-font: " + css-family(display-font) + ", Georgia, serif;",
    "}",
    "",
  ).join("\n")
}
