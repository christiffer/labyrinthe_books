#import "/books/lib/components.typ": power-entry
#import "/books/lib/data.typ": data-files, each-file, load-data
#import "/books/lib/markdown.typ": prose
#let files = yaml("../../data/_files.yaml")
#let entry = power-entry.with(heading-level: 3)

== Table 9

\[1,500pts Post 8th Level\]

#each-file(files, "post_8th/table_9", entry)

== Table 10

\[3,000pts Post 8th Level\]

// The note printed before Shadow Play applies to it and the abilities after it.
#for path in data-files(files, "post_8th/table_10") {
  if path.ends-with("/shadow_play.yaml") {
    prose(read("../../text/post_8th_3_table_10.md"))
  }
  entry(load-data(path))
}

== Table 11

\[5,250pts Post 8th Level\]

#each-file(files, "post_8th/table_11", entry)

== Table 12

\[7,500pts Post 8th Level\]

#each-file(files, "post_8th/table_12", entry)
