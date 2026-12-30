// Helpers for chapters that include every data file in a folder.
//
// Typst can't list directories, so scripts/generate.sh writes
// books/<book>/data/_files.yaml, which maps each data folder to its files in
// book order, as root-relative paths. A chapter loads it with
// `yaml("../data/_files.yaml")` and passes it in here.

// Load a data file by path, whatever its format.
#let load-data(path) = if path.ends-with(".json") { json(path) } else {
  yaml(path)
}

// The paths of the files in `folder` (e.g. "costs", "races/elves"), in book order.
#let data-files(files, folder) = {
  assert(
    folder in files,
    message: "no data folder \""
      + folder
      + "\" in _files.yaml (run `devbox run generate`)",
  )
  files.at(folder)
}

// Render every file in `folder` with `render` (which gets the loaded data), with
// `separator` between entries.
//   #each-file(yaml("../data/_files.yaml"), "multiclass_options", class-entry, separator: pagebreak())
#let each-file(files, folder, render, separator: none) = {
  data-files(files, folder).map(path => render(load-data(path))).join(separator)
}

// The paths of the standard classes in `books` that have an "at 8th level"
// section (`at_8th`, #600): the class files in each book's `classes…` and
// `advanced_classes` data folders, in book order. Evolution (Classes) prints
// their by-level tables, so a class joins them when it gets the section.
#let at-8th-classes(books) = (
  books
    .map(book => yaml("/books/" + book + "/data/_files.yaml")
      .pairs()
      .filter(((folder, _)) => (
        folder.split("/").first() in ("classes", "advanced_classes")
      ))
      .map(((_, paths)) => paths))
    .flatten()
    .filter(path => "at_8th" in load-data(path))
)
