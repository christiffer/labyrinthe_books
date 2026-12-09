---
applyTo: "**/*.typ"
---
When working with Typst files (`.typ`), please adhere to the following best practices:

1.  **Separation of Content and Style**:
    *   Keep the main `.typ` files focused on the content of the rulebooks.
    *   Define styles, colors, fonts, and layout in separate `.typ` files (e.g., a `styles.typ` or similar). Import these into the main files.
    *   For example, define a color palette in a style file:
        ```typst
        #let primary-color = rgb("#1f77b4")
        #let secondary-color = rgb("#ff7f0e")
        ```
        And then use it in the main file:
        ```typst
        #import "styles.typ": *
        #set text(fill: primary-color)
        ```

2.  **Use Functions for Reusable Components**:
    *   Encapsulate reusable layout components in functions. This is especially useful for things like stat blocks, callout boxes, or custom tables.
    *   Example of a simple callout box function:
        ```typst
        #let callout(title, body) = {
          rect(
            width: 100%,
            inset: 10pt,
            fill: luma(240),
            radius: 4pt,
            stroke: 1pt + luma(180),
          )[
            #text(weight: "bold", title)
            #v(8pt)
            #body
          ]
        }
        ```

3.  **Logical Document Structure**:
    *   Use headings (`=`, `==`, `===`) to structure the document logically.
    *   Use labels and references (`<label>`, `@label`) for all figures, tables, and sections that might be referenced elsewhere. This makes it easy to maintain correct numbering.
        ```typst
        = Introduction <intro>

        As we see in @intro, ...
        ```

4.  **Data-driven Content**:
    *   For tables and repetitive content, use YAML data files (prose fields are Markdown; see CLAUDE.md).
    *   Typst can import this data and programmatically generate content. For example, `data/multiclass_options/` contains one YAML file per class.
        ```typst
        #let class-data = yaml("../data/multiclass_options/acrobat.yaml")
        // now use class-data to build tables and descriptions
        ```

5.  **Code Readability**:
    *   Use comments (`//` for single-line, `/* ... */` for multi-line) to explain complex parts of your Typst code.
    *   Format your code consistently. Use indentation to show nesting within functions and content blocks.

By following these guidelines, we can ensure the rulebook source files are maintainable, scalable, and easy to collaborate on.
