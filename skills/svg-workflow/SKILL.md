---
name: svg-workflow
description: Use when working with SVG files, Inkscape, or graphic design tasks. Provides Inkscape CLI reference, SVG generation patterns, and auto-preview workflow.
version: 0.1.0
---

# SVG Workflow

This skill activates when working with SVG files, Inkscape, or graphic design tasks.

## Auto-Preview Rule

**After ANY SVG creation or modification, ALWAYS preview the result:**

```bash
uv run --project $CLAUDE_PLUGIN_ROOT $CLAUDE_PLUGIN_ROOT/scripts/preview.py <svg-path>
```

Then read the exported PNG (in `screenshots/`) to verify visually. If Playwright MCP is available, use `browser_navigate` to open the PNG. Otherwise, use the Read tool on the PNG file.

## Available Commands

| Command | Purpose |
|---------|---------|
| `/inkscape:create` | Generate SVG from description |
| `/inkscape:convert` | Convert between formats |
| `/inkscape:edit` | Modify existing SVG |
| `/inkscape:batch` | Bulk process files |
| `/inkscape:info` | Query SVG metadata |

## Script Execution

All Python scripts run in the plugin's uv environment:
```bash
uv run --project $CLAUDE_PLUGIN_ROOT <script.py>
```

Generated scripts are self-contained — they import only `svgwrite`, `lxml`, and standard library.

## Inkscape CLI Quick Reference

### Export/Convert
```bash
inkscape --export-type=png --export-dpi=150 --export-filename=out.png input.svg
inkscape --export-type=pdf --export-filename=out.pdf input.svg
inkscape --export-type=png --export-width=512 --export-height=512 --export-filename=icon.png input.svg
inkscape --export-area-drawing --export-type=png input.svg   # crop to content
```

### Query
```bash
inkscape --query-width --query-height input.svg
inkscape --query-all input.svg                              # all object bounding boxes
inkscape --query-id=myObject --query-width input.svg
```

### Actions (batch operations on the SVG)
```bash
inkscape --actions="select-all;object-to-path" --export-overwrite input.svg
inkscape --actions="select-by-id:rect1;transform-rotate:45;export-filename:out.svg;export-do" input.svg
```

### Common Actions
| Action | Description |
|--------|-------------|
| `select-all` | Select all objects |
| `select-by-id:ID` | Select by element ID |
| `select-by-element:TAG` | Select by SVG tag (rect, path, etc.) |
| `object-to-path` | Convert shapes to paths |
| `object-stroke-to-path` | Convert strokes to filled paths |
| `object-align:left page` | Align objects |
| `object-simplify-path` | Reduce path node count |
| `transform-rotate:DEGREES` | Rotate selected objects |
| `transform-scale:FACTOR` | Scale selected objects |
| `export-plain-svg` | Remove Inkscape-specific attributes |
| `export-do` | Trigger export with current settings |

## SVG Namespaces

Inkscape SVGs use these namespaces:
```python
ns = {
    "svg": "http://www.w3.org/2000/svg",
    "xlink": "http://www.w3.org/1999/xlink",
    "inkscape": "http://www.inkscape.org/namespaces/inkscape",
    "sodipodi": "http://sodipodi.sourceforge.net/DTD/sodipodi-0.0.dtd",
}
```

Layers are `<svg:g>` elements with `inkscape:groupmode="layer"` and `inkscape:label="Layer Name"`.
