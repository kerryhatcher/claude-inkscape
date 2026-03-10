---
name: info
description: Query SVG file metadata — dimensions, objects, layers, bounding boxes
---

# /inkscape:info

Query metadata about an SVG file using Inkscape's CLI.

## Instructions

### 1. Identify the Target

Determine the SVG file path from the user's request. Confirm it exists.

### 2. Run Queries

Use Inkscape CLI query flags to extract information:

**Document dimensions:**
```bash
inkscape --query-width --query-height input.svg
```

**All object bounding boxes:**
```bash
inkscape --query-all input.svg
```
Output format: `id,x,y,width,height` (one per line)

**Specific object info:**
```bash
inkscape --query-id=objectId --query-x --query-y --query-width --query-height input.svg
```

### 3. Parse SVG Structure (Optional)

For richer info (layers, groups, text content), read the SVG and parse with lxml:

```python
from lxml import etree

tree = etree.parse("input.svg")
root = tree.getroot()
ns = {
    "svg": "http://www.w3.org/2000/svg",
    "inkscape": "http://www.inkscape.org/namespaces/inkscape",
}

# List layers
for g in root.findall(".//svg:g[@inkscape:groupmode='layer']", ns):
    label = g.get(f'{{{ns["inkscape"]}}}label', "unnamed")
    print(f"Layer: {label}")
```

### 4. Present Results

Format the output clearly:
- **Document**: width, height, viewBox
- **Layers**: name, visibility, lock status
- **Objects**: count by type (rect, circle, path, text, etc.)
- **Bounding boxes**: for queried objects

## No Preview

This command does not auto-preview since it's information-only.
