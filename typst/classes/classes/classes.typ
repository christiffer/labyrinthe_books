#import  "../../functions.typ": json_to_class

= Multiclass Options

// There's not yet a glob or list_dir function in Typst, so we have to manually print each class file.
// Another option would be to use a single JSON file with all classes, but that would be harder to maintain the rules.
#json_to_class(json("acrobat.json"))
#pagebreak()
#json_to_class(json("adventurer.json"))
