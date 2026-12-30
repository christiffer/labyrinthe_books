#import "/books/lib/markdown.typ": prose

// One part per conversion chunk (#45), in the source's order.

= Churches

#for n in range(1, 11) {
  prose(read("../text/churches/" + str(n) + ".md"))
}
