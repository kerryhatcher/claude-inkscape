---
name: batch
description: Batch process multiple SVG files with consistent operations (convert, resize, edit)
---

# /inkscape:batch

Apply operations to multiple files at once.

## Instructions

### 1. Identify the Operation

Determine from the user's request:
- **Input pattern**: which files to process (glob pattern or directory)
- **Operation**: what to do (convert, resize, edit, etc.)
- **Output**: where results go (directory, naming pattern)

### 2. Discover Files

Use the Glob tool to find matching files. Confirm the file list with the user before proceeding.

### 3. Execute the Operation

For each file, run the appropriate Inkscape CLI command or Python script.

**Batch convert example:**
```bash
# Convert all SVGs in icons/ to 64x64 PNGs
for file in icons/*.svg; do
    inkscape --export-type=png --export-width=64 --export-height=64 \
        --export-filename="icons/png/$(basename "${file%.svg}.png")" "$file"
done
```

**Batch edit example (Python):**
Write a single Python script that processes all files:
```python
import glob
from lxml import etree

def batch_edit(pattern: str, output_dir: str):
    ns = {"svg": "http://www.w3.org/2000/svg"}
    for svg_path in glob.glob(pattern):
        tree = etree.parse(svg_path)
        # ... apply edits ...
        output_path = f"{output_dir}/{Path(svg_path).name}"
        tree.write(output_path, xml_declaration=True, encoding="utf-8")
```

Execute: `uv run --project $CLAUDE_PLUGIN_ROOT batch_<name>.py`

### 4. Report Results

Provide a summary:
- Total files processed
- Successful / failed count
- Any errors with file names
- Output directory location

### 5. Preview (Optional)

For batch operations, preview a sample (first 1-3 results) rather than all files:
1. Run preview on first output: `uv run --project $CLAUDE_PLUGIN_ROOT $CLAUDE_PLUGIN_ROOT/scripts/preview.py <first-output>`
2. Display the PNG with the Read tool

## Important

- Always confirm the file list before processing
- Create output directories if they don't exist
- Never overwrite input files unless explicitly requested
- Report progress for large batches (10+ files)
