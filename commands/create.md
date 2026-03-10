---
name: create
description: Create an SVG file from a natural language description using Python and svgwrite
---

# /inkscape:create

Generate an SVG file from a description using Python's `svgwrite` library.

## Instructions

You are creating an SVG file based on the user's description. Follow these steps exactly:

### 1. Understand the Request

Ask clarifying questions if the description is ambiguous about:
- Dimensions (default to 800x600 if unspecified)
- Colors and style
- Level of detail needed

### 2. Generate a Self-Contained Python Script

Write a Python script that:
- Imports only `svgwrite` (and standard library modules if needed)
- Creates the SVG using `svgwrite.Drawing`
- Saves to an output file in the current working directory
- Uses descriptive variable names
- Sets an appropriate `viewBox` for scalability

**Template structure:**
```python
import svgwrite

def create_svg(output_path: str):
    dwg = svgwrite.Drawing(output_path, size=("800px", "600px"), viewBox="0 0 800 600")
    # ... add elements ...
    dwg.save()

if __name__ == "__main__":
    create_svg("output.svg")
```

### 3. Write and Execute the Script

1. Write the script to a file named `create_<descriptive-name>.py` in the CWD
2. Run it: `uv run --project $CLAUDE_PLUGIN_ROOT create_<name>.py`
3. Verify the SVG file was created

### 4. Auto-Preview

After creating the SVG, ALWAYS preview it:

1. Run: `uv run --project $CLAUDE_PLUGIN_ROOT $CLAUDE_PLUGIN_ROOT/scripts/preview.py <svg-path>`
2. Use Playwright MCP to take a screenshot of the exported PNG: read the PNG file with the Read tool
3. If Playwright is unavailable, report the PNG path to the user

### 5. Iterate

Ask the user if they want any changes. If yes, modify the script and re-run.

## Important

- Scripts must be self-contained — do NOT import from `$CLAUDE_PLUGIN_ROOT/scripts/`
- Always use `uv run --project $CLAUDE_PLUGIN_ROOT` to execute scripts
- Always set `viewBox` for proper scaling
- Use semantic SVG elements where appropriate (e.g., `<title>`, `<desc>`)
