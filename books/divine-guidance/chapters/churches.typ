#import "/books/lib/components.typ": prose-with-powers

// One part per conversion chunk (#45), in the source's order.

= Churches

#for n in range(1, 11) {
  // A church's denominational miracle is Words From Above's file, named
  // in the text by a `<!-- power: … -->` line.
  prose-with-powers(read("../text/churches/" + str(n) + ".md"))
}
