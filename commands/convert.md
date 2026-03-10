---
name: convert
description: Convert SVG files to other formats (PNG, PDF, EPS, PS) or between supported formats using Inkscape CLI
---

# /inkscape:convert

Convert files between formats using Inkscape's CLI.

## Supported Formats

SVG, PNG, PDF, EPS, PS, EMF, WMF, XAML

## Instructions

### 1. Identify Input and Output

Determine from the user's request:
- **Source file**: path to input file (required)
- **Target format**: output format (required)
- **Output path**: where to save (optional, defaults to input name with new extension)
- **DPI**: resolution for bitmap output (optional, default 150)
- **Dimensions**: width/height in pixels for bitmap output (optional)

If any required info is missing, ask the user.

### 2. Validate Input

- Confirm the source file exists
- Confirm the target format is supported

### 3. Run Conversion

Build the Inkscape CLI command:

```bash
inkscape --export-type=<format> --export-filename=<output> [--export-dpi=<dpi>] [--export-width=<w>] [--export-height=<h>] <input>
```

Examples:
- SVG to PNG: `inkscape --export-type=png --export-dpi=150 --export-filename=out.png input.svg`
- SVG to PDF: `inkscape --export-type=pdf --export-filename=out.pdf input.svg`
- SVG to PNG at specific size: `inkscape --export-type=png --export-width=512 --export-height=512 --export-filename=icon.png input.svg`

### 4. Auto-Preview

If the output is a visual format (PNG, SVG), preview it:
1. For PNG output: read the PNG file directly with the Read tool
2. For SVG output: run `uv run --project $CLAUDE_PLUGIN_ROOT $CLAUDE_PLUGIN_ROOT/scripts/preview.py <svg-path>` then read the PNG

### 5. Report Results

Tell the user:
- Output file path and size
- Any warnings from Inkscape

## Common Options

| Flag | Description |
|------|-------------|
| `--export-dpi=N` | Resolution (default 96, recommend 150 for preview) |
| `--export-width=N` | Width in pixels (overrides DPI) |
| `--export-height=N` | Height in pixels (overrides DPI) |
| `--export-area-page` | Export full page area |
| `--export-area-drawing` | Export drawing area only (crop to content) |
| `--export-text-to-path` | Convert text to paths (useful for PDF) |
| `--export-plain-svg` | Remove Inkscape-specific attributes |
| `--export-background=COLOR` | Background color for PNG |
| `--export-background-opacity=N` | Background opacity (0.0-1.0) |
