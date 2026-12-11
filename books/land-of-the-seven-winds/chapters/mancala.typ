#import "/books/lib/markdown.typ": prose

= Mancala

#prose(read("../text/mancala.md"))

// The board: a large oval (a Mancala) at each end, two rows of six hollows
// between them. HTML can't lay out shapes, so the web site gets an SVG.
#let board = {
  let hollow = circle(radius: 0.5cm, stroke: 0.6pt)
  let store = ellipse(width: 1.5cm, height: 3.6cm, stroke: 0.6pt)
  let row = stack(dir: ltr, spacing: 0.35cm, ..(hollow,) * 6)
  align(center, stack(
    dir: ltr,
    spacing: 0.2cm,
    store,
    align(horizon, stack(dir: ttb, spacing: 0.35cm, row, row)),
    store,
  ))
}

#context if target() == "html" {
  html.frame(block(width: 12cm, board))
} else {
  block(width: 12cm, board)
}

#prose(read("../text/mancala_play.md"))
