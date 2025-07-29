---
applyTo: "**"
---
# Copilot Instructions for Labyrinthe Rulebooks

This repository contains the source files for a series of rulebooks for the Labyrinthe live role-playing game. The rulebooks are written in [Typst](https://typst.app/), a modern typesetting system.

## Repository Structure

*   `typst/`: This directory contains the source files for the new version of the rulebooks, organised into subdirectories for each book.
    *   Each subdirectory in `typst/` represents a single rulebook.
    *   The main file for each rulebook is `main.typ` inside its respective subdirectory.
    *   The first book being worked on is the "Evolution (Classes)" rulebook, with sources located in the `typst/classes` directory.
*   `old_srcs/`: This directory contains the source files for the old version of the rulebooks, which are being converted from. Do not edit files in this directory.

## Development Workflow

1.  **Editing:** When asked to work on a rulebook, locate the correct subdirectory within the `typst/` directory. The main file is always `main.typ`.
2.  **Building:** The project is built using `typst`. The GitHub workflow in `.github/workflows/build.yml` uses a matrix to build each book. To build a book locally, you would `cd` into the book's directory (e.g., `typst/classes`) and run `typst compile main.typ`.
3.  **Typst Best Practices:** When editing `.typ` files, refer to the `.github/instructions/typst.instructions.md` file for specific guidelines.

## Key Technologies

*   **Typst:** The primary language for creating the rulebooks.
*   **GitHub Actions:** Used for CI/CD to build the PDFs.

# Further Instructions
You should add any files in `.github/instructions` to the context as these files contain valuable format hints.
