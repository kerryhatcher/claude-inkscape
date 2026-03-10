---
name: edit
description: Edit an existing SVG file — change colors, text, transforms, layers, and more
---

# /inkscape:edit

Modify an existing SVG file using Python (`lxml`) or Inkscape CLI actions.

## Instructions

### 1. Read the SVG

First, read the target SVG file to understand its structure:
- Use the Read tool to view the SVG source
- Identify elements by their IDs, classes, or element types
- Note namespaces (Inkscape SVGs use `inkscape:` and `sodipodi:` namespaces)

### 2. Choose the Right Tool

**Use lxml (Python script) for:**
- Changing colors (fill, stroke)
- Modifying text content
- Adding/removing elements
- Changing attributes (width, height, opacity, etc.)
- Manipulating CSS styles
- Working with layers (Inkscape groups with `inkscape:groupmode="layer"`)

**Use Inkscape CLI actions for:**
- `object-to-path` — convert shapes to paths
- `object-stroke-to-path` — convert strokes to paths
- `object-align` — align objects
- `object-simplify-path` — reduce path nodes
- `transform-rotate` — rotate objects
- `transform-scale` — scale objects
- `export-plain-svg` — clean Inkscape-specific attributes

### 3. For lxml Edits: Generate a Python Script

Write a self-contained script using `lxml.etree`:

```python
from lxml import etree

def edit_svg(input_path: str, output_path: str):
    tree = etree.parse(input_path)
    root = tree.getroot()

    # Define namespaces
    ns = {
        "svg": "http://www.w3.org/2000/svg",
        "inkscape": "http://www.inkscape.org/namespaces/inkscape",
    }

    # Example: change all rect fills to blue
    for rect in root.findall(".//svg:rect", ns):
        rect.set("fill", "#0000ff")

    tree.write(output_path, xml_declaration=True, encoding="utf-8")

if __name__ == "__main__":
    edit_svg("input.svg", "output.svg")
```

Execute: `uv run --project $CLAUDE_PLUGIN_ROOT edit_<name>.py`

### 4. For Inkscape CLI Actions

```bash
inkscape --actions="select-all;object-to-path" --export-overwrite input.svg
```

Multiple actions can be chained with `;`:
```bash
inkscape --actions="select-by-id:myRect;transform-rotate:45;export-filename:rotated.svg;export-do" input.svg
```

### 5. Auto-Preview

After editing, ALWAYS preview:
1. Run: `uv run --project $CLAUDE_PLUGIN_ROOT $CLAUDE_PLUGIN_ROOT/scripts/preview.py <svg-path>`
2. Display the PNG with the Read tool

### 6. Iterate

Ask if the user wants further changes.

## Important

- Always preserve the original file unless the user says to overwrite
- Default: save edited version as `<name>_edited.svg`
- Handle SVG namespaces correctly — Inkscape SVGs have multiple namespaces
- Scripts must be self-contained (no plugin imports)
