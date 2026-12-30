#import "/books/lib/markdown.typ": prose

// One part per conversion chunk (#45), in the source's order.

= Lesser Faiths

#for n in range(1, 3) {
  prose(read("../text/lesser_faiths/" + str(n) + ".md"))
}
