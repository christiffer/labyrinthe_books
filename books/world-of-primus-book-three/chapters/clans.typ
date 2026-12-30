#import "/books/lib/markdown.typ": prose

// The chapter's headings are in its Markdown: a grey banner heading in the source is #.
// One part per conversion chunk (#113), in the source's order.
#prose(read("../text/clans/1.md"))
#prose(read("../text/clans/2.md"))
#prose(read("../text/clans/3.md"))
#prose(read("../text/clans/4.md"))
