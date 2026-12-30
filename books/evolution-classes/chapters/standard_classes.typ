#import "/books/lib/components.typ": by-level-entry
#import "/books/lib/data.typ": at-8th-classes
#import "/books/lib/markdown.typ": prose

= Standard Classes by Level

#prose(read("../text/standard_classes.md"))

// Every class with an "at 8th level" section, from its own book's file (shared
// content, #161, #600). A class joins by getting that section: don't list it.
#for path in at-8th-classes((
  "en-garde",
  "at-the-sharp-end",
  "oraculum-insight",
  "words-from-above",
  "wizards-grimoire",
  "druids-way",
)) {
  by-level-entry(path)
}
