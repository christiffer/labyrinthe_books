# Labyrinthe Rulebooks

This repository contains the source files for a series of rulebooks for the Labyrinthe live role-playing game. The rulebooks are written in [Typst](https://typst.app/), a modern typesetting system.

The first book being worked on is the "Evolution (Classes)" rulebook, with sources located in the `typst/classes` directory.

## Repository Structure

*   `typst/`: This directory contains the source files for the new version of the rulebooks, organised into subdirectories for each book.
    *   `typst/classes/`: Contains the source for the "Evolution (Classes)" rulebook.
*   `old_srcs/`: This directory contains the source files for the old version of the rulebooks, which are being converted from.

## Building

To build the rulebooks, you will need to have Typst installed. You can find installation instructions on the [Typst website](https://typst.app/docs/install/).

Once you have Typst installed, you can build a specific rulebook by running the following command. For example, to build the "Evolution (Classes)" book:

```sh
cd typst/classes
typst compile main.typ
```

This will create a PDF file named `main.pdf` in the `typst/classes/` directory.

## Contributing

Contributions are welcome! If you would like to contribute to the rulebooks, please open an issue or submit a pull request.
