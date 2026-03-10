# Inkscape Plugin Implementation Plan

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Claude Code plugin that enables conversational interaction with Inkscape for SVG creation, format conversion, editing, batch processing, and metadata queries.

**Architecture:** Command-centric plugin with 5 slash commands, 1 specialized agent, 1 auto-activating skill, and a shared preview system. Python scripts use `svgwrite`/`lxml` managed via `uv`, executed with `--project $CLAUDE_PLUGIN_ROOT` for environment isolation. Inkscape CLI handles format conversion and queries.

**Tech Stack:** Python (uv-managed), svgwrite, lxml, Inkscape CLI 1.1+, Playwright MCP (for preview)

**Spec:** `docs/superpowers/specs/2026-03-09-inkscape-plugin-design.md`

**Prerequisites:** Working on branch `feat/inkscape-plugin` (already created). All commits go to this branch.

**Note on preview.py:** The preview script exports SVG to PNG only. Displaying the PNG to the user is handled by the calling commands/skill (via Playwright MCP or Read tool), since Playwright MCP is a Claude-level tool not callable from Python.

---

## Chunk 1: Project Foundation

### Task 1: Initialize Python project and plugin manifest

**Files:**
- Create: `.claude-plugin/plugin.json`
- Create: `pyproject.toml`
- Modify: `.gitignore`
- Create: `CLAUDE.md`

- [ ] **Step 1: Create plugin.json**

Create `.claude-plugin/plugin.json`:
```json
{
  "name": "inkscape",
  "version": "0.1.0",
  "description": "Interact with Inkscape for SVG creation, conversion, editing, and batch processing",
  "author": {
    "name": "kwhatcher"
  },
  "license": "LGPL-2.1",
  "keywords": ["inkscape", "svg", "graphics", "conversion", "design"]
}
```

- [ ] **Step 2: Create pyproject.toml**

Create `pyproject.toml`:
```toml
[project]
name = "claude-inkscape"
version = "0.1.0"
description = "Claude Code plugin for Inkscape interaction"
requires-python = ">=3.10"
dependencies = [
    "svgwrite>=1.4",
    "lxml>=5.0",
]

[dependency-groups]
dev = [
    "pytest>=8.0",
    "ruff>=0.4",
]

[tool.ruff]
line-length = 120
target-version = "py310"

[tool.ruff.lint]
select = ["E", "F", "I", "W"]

[tool.pytest.ini_options]
testpaths = ["tests"]
```

- [ ] **Step 3: Add screenshots/ to .gitignore**

Append to `.gitignore`:
```
# Plugin preview screenshots
screenshots/
```

- [ ] **Step 4: Create CLAUDE.md**

Create `CLAUDE.md`:
```markdown
# claude-inkscape

Claude Code plugin for interacting with Inkscape.

## Development

- Use `uv` for all Python commands (never system Python)
- Use `ruff` for linting: `uv run ruff check .`
- Run tests: `uv run pytest`
- Plugin scripts execute via: `uv run --project $CLAUDE_PLUGIN_ROOT <script>`
- Generated SVG scripts are self-contained (no plugin imports)

## Structure

- `commands/` — Slash commands (markdown files)
- `agents/` — Subagent definitions
- `skills/` — Auto-activating skills
- `scripts/` — Python utilities (preview, SVG helpers)

## Inkscape CLI

Targets Inkscape 1.1+ CLI interface. Key flags:
- `--export-type=<png|pdf|eps|ps|svg>` — output format
- `--export-filename=<path>` — output file
- `--export-dpi=<n>` — resolution (default 96)
- `--actions=<action(:arg)[;action(:arg)]>` — batch actions
- `--query-all` / `--query-width` / `--query-height` — metadata queries
```

- [ ] **Step 5: Install dependencies**

Run: `cd /home/kwhatcher/projects/claude-inkscape && uv sync --group dev`
Expected: Dependencies installed (including pytest and ruff), `.venv/` created, `uv.lock` generated.

- [ ] **Step 6: Verify setup**

Run: `cd /home/kwhatcher/projects/claude-inkscape && uv run python -c "import svgwrite; import lxml; print('OK')"`
Expected: Prints `OK`

- [ ] **Step 7: Lint**

Run: `cd /home/kwhatcher/projects/claude-inkscape && uv run ruff check .`
Expected: No errors

- [ ] **Step 8: Commit**

```bash
git add .claude-plugin/plugin.json pyproject.toml .gitignore CLAUDE.md uv.lock
git commit -m "feat: initialize plugin manifest, Python project, and CLAUDE.md"
```

---

### Task 2: Create shared utility scripts

**Files:**
- Create: `scripts/__init__.py`
- Create: `scripts/svg_utils.py`
- Create: `tests/__init__.py`
- Create: `tests/test_svg_utils.py`

- [ ] **Step 1: Create directory structure**

```bash
mkdir -p scripts tests
touch scripts/__init__.py tests/__init__.py
```

- [ ] **Step 2: Write failing tests for svg_utils**

Create `tests/test_svg_utils.py`:
```python
import os
import tempfile
from pathlib import Path

from scripts.svg_utils import validate_svg_file, ensure_screenshots_dir, get_output_path


def test_validate_svg_file_with_valid_svg():
    with tempfile.NamedTemporaryFile(suffix=".svg", mode="w", delete=False) as f:
        f.write('<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100"></svg>')
        f.flush()
        assert validate_svg_file(f.name) is True
    os.unlink(f.name)


def test_validate_svg_file_with_missing_file():
    assert validate_svg_file("/nonexistent/file.svg") is False


def test_validate_svg_file_with_non_svg():
    with tempfile.NamedTemporaryFile(suffix=".txt", mode="w", delete=False) as f:
        f.write("not an svg")
        f.flush()
        assert validate_svg_file(f.name) is False
    os.unlink(f.name)


def test_ensure_screenshots_dir_creates_directory(tmp_path):
    screenshots = ensure_screenshots_dir(str(tmp_path))
    assert screenshots.exists()
    assert screenshots.name == "screenshots"


def test_ensure_screenshots_dir_is_idempotent(tmp_path):
    screenshots = ensure_screenshots_dir(str(tmp_path))
    screenshots2 = ensure_screenshots_dir(str(tmp_path))
    assert screenshots == screenshots2


def test_get_output_path_changes_extension():
    result = get_output_path("/path/to/file.svg", "png")
    assert result == "/path/to/file.png"


def test_get_output_path_with_custom_output():
    result = get_output_path("/path/to/file.svg", "pdf", output_path="/other/out.pdf")
    assert result == "/other/out.pdf"
```

- [ ] **Step 3: Run tests to verify they fail**

Run: `cd /home/kwhatcher/projects/claude-inkscape && uv run pytest tests/test_svg_utils.py -v`
Expected: FAIL with `ModuleNotFoundError` or `ImportError`

- [ ] **Step 4: Implement svg_utils.py**

Create `scripts/svg_utils.py`:
```python
"""Shared utility functions for the Inkscape plugin."""

import os
import shutil
import subprocess
from pathlib import Path


def validate_svg_file(filepath: str) -> bool:
    """Check that a file exists and appears to be valid SVG."""
    path = Path(filepath)
    if not path.exists():
        return False
    if path.suffix.lower() != ".svg":
        return False
    try:
        content = path.read_text(encoding="utf-8", errors="ignore")[:500]
        return "<svg" in content.lower()
    except OSError:
        return False


def ensure_screenshots_dir(project_root: str) -> Path:
    """Create screenshots/ directory in the project root if it doesn't exist."""
    screenshots = Path(project_root) / "screenshots"
    screenshots.mkdir(exist_ok=True)
    return screenshots


def get_output_path(input_path: str, target_format: str, output_path: str | None = None) -> str:
    """Derive output file path from input path and target format."""
    if output_path:
        return output_path
    p = Path(input_path)
    return str(p.with_suffix(f".{target_format}"))


def find_inkscape() -> str | None:
    """Find the inkscape binary in PATH. Returns path or None."""
    return shutil.which("inkscape")


def run_inkscape(args: list[str], timeout: int = 120) -> subprocess.CompletedProcess:
    """Run an inkscape CLI command and return the result."""
    inkscape = find_inkscape()
    if not inkscape:
        raise FileNotFoundError(
            "Inkscape not found in PATH. Install from https://inkscape.org/release/"
        )
    return subprocess.run(
        [inkscape, *args],
        capture_output=True,
        text=True,
        timeout=timeout,
    )
```

- [ ] **Step 5: Run tests to verify they pass**

Run: `cd /home/kwhatcher/projects/claude-inkscape && uv run pytest tests/test_svg_utils.py -v`
Expected: All 7 tests PASS

- [ ] **Step 6: Lint**

Run: `cd /home/kwhatcher/projects/claude-inkscape && uv run ruff check .`
Expected: No errors

- [ ] **Step 7: Commit**

```bash
git add scripts/ tests/
git commit -m "feat: add svg_utils shared utilities with tests"
```

---

### Task 3: Create preview script

**Files:**
- Create: `scripts/preview.py`
- Create: `tests/test_preview.py`

- [ ] **Step 1: Write failing tests for preview**

Create `tests/test_preview.py`:
```python
import os
import subprocess
import tempfile
from pathlib import Path
from unittest.mock import patch, MagicMock

from scripts.preview import export_svg_to_png, preview_svg


SAMPLE_SVG = '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100"><rect width="100" height="100" fill="red"/></svg>'


def _create_temp_svg(content: str = SAMPLE_SVG) -> str:
    f = tempfile.NamedTemporaryFile(suffix=".svg", mode="w", delete=False)
    f.write(content)
    f.close()
    return f.name


def test_export_svg_to_png_calls_inkscape():
    svg_path = _create_temp_svg()
    try:
        with patch("scripts.preview.run_inkscape") as mock_run:
            mock_run.return_value = MagicMock(returncode=0, stderr="")
            result = export_svg_to_png(svg_path, "/tmp/out.png", dpi=150)
            assert result == "/tmp/out.png"
            mock_run.assert_called_once()
            call_args = mock_run.call_args[0][0]
            assert "--export-type=png" in call_args
            assert "--export-dpi=150" in call_args
    finally:
        os.unlink(svg_path)


def test_export_svg_to_png_raises_on_missing_file():
    try:
        export_svg_to_png("/nonexistent.svg", "/tmp/out.png")
        assert False, "Should have raised"
    except FileNotFoundError:
        pass


def test_export_svg_to_png_raises_on_inkscape_error():
    svg_path = _create_temp_svg()
    try:
        with patch("scripts.preview.run_inkscape") as mock_run:
            mock_run.return_value = MagicMock(returncode=1, stderr="Some error")
            try:
                export_svg_to_png(svg_path, "/tmp/out.png")
                assert False, "Should have raised"
            except RuntimeError as e:
                assert "Some error" in str(e)
    finally:
        os.unlink(svg_path)


def test_preview_svg_returns_png_path(tmp_path):
    svg_path = _create_temp_svg()
    try:
        with patch("scripts.preview.export_svg_to_png") as mock_export:
            expected_png = str(tmp_path / "screenshots" / "test.png")
            mock_export.return_value = expected_png
            result = preview_svg(svg_path, project_root=str(tmp_path))
            assert result == expected_png
    finally:
        os.unlink(svg_path)
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `cd /home/kwhatcher/projects/claude-inkscape && uv run pytest tests/test_preview.py -v`
Expected: FAIL with `ImportError`

- [ ] **Step 3: Implement preview.py**

Create `scripts/preview.py`:
```python
"""Preview SVG files by exporting to PNG via Inkscape CLI."""

import sys
from pathlib import Path

from scripts.svg_utils import validate_svg_file, ensure_screenshots_dir, run_inkscape


def export_svg_to_png(svg_path: str, png_path: str, dpi: int = 150) -> str:
    """Export an SVG file to PNG using Inkscape CLI."""
    if not Path(svg_path).exists():
        raise FileNotFoundError(f"SVG file not found: {svg_path}")

    result = run_inkscape([
        "--export-type=png",
        f"--export-dpi={dpi}",
        f"--export-filename={png_path}",
        svg_path,
    ])

    if result.returncode != 0:
        raise RuntimeError(f"Inkscape export failed: {result.stderr}")

    return png_path


def preview_svg(svg_path: str, project_root: str = ".", dpi: int = 150) -> str:
    """Export SVG to PNG in screenshots/ directory and return the PNG path."""
    if not validate_svg_file(svg_path):
        raise ValueError(f"Invalid or missing SVG file: {svg_path}")

    screenshots_dir = ensure_screenshots_dir(project_root)
    svg_name = Path(svg_path).stem
    png_path = str(screenshots_dir / f"{svg_name}.png")

    return export_svg_to_png(svg_path, png_path, dpi=dpi)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: preview.py <svg-path> [project-root]")
        sys.exit(1)

    svg_file = sys.argv[1]
    root = sys.argv[2] if len(sys.argv) > 2 else "."

    try:
        png = preview_svg(svg_file, project_root=root)
        print(f"PNG exported to: {png}")
    except (FileNotFoundError, ValueError, RuntimeError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `cd /home/kwhatcher/projects/claude-inkscape && uv run pytest tests/test_preview.py -v`
Expected: All 4 tests PASS

- [ ] **Step 5: Lint**

Run: `cd /home/kwhatcher/projects/claude-inkscape && uv run ruff check .`
Expected: No errors

- [ ] **Step 6: Commit**

```bash
git add scripts/preview.py tests/test_preview.py
git commit -m "feat: add preview script for SVG-to-PNG export via Inkscape CLI"
```

---

## Chunk 2: Commands

### Task 4: Create /inkscape:create command

**Files:**
- Create: `commands/create.md`

- [ ] **Step 1: Create create.md**

Create `commands/create.md`:
```markdown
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
```

- [ ] **Step 2: Commit**

```bash
git add commands/create.md
git commit -m "feat: add /inkscape:create command for SVG generation"
```

---

### Task 5: Create /inkscape:convert command

**Files:**
- Create: `commands/convert.md`

- [ ] **Step 1: Create convert.md**

Create `commands/convert.md`:
```markdown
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
```

- [ ] **Step 2: Commit**

```bash
git add commands/convert.md
git commit -m "feat: add /inkscape:convert command for format conversion"
```

---

### Task 6: Create /inkscape:edit command

**Files:**
- Create: `commands/edit.md`

- [ ] **Step 1: Create edit.md**

Create `commands/edit.md`:
```markdown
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
```

- [ ] **Step 2: Commit**

```bash
git add commands/edit.md
git commit -m "feat: add /inkscape:edit command for SVG modification"
```

---

### Task 7: Create /inkscape:batch command

**Files:**
- Create: `commands/batch.md`

- [ ] **Step 1: Create batch.md**

Create `commands/batch.md`:
```markdown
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
```

- [ ] **Step 2: Commit**

```bash
git add commands/batch.md
git commit -m "feat: add /inkscape:batch command for bulk SVG processing"
```

---

### Task 8: Create /inkscape:info command

**Files:**
- Create: `commands/info.md`

- [ ] **Step 1: Create info.md**

Create `commands/info.md`:
```markdown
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
```

- [ ] **Step 2: Commit**

```bash
git add commands/info.md
git commit -m "feat: add /inkscape:info command for SVG metadata queries"
```

---

## Chunk 3: Agent, Skill, and Installation

### Task 9: Create SVG creator agent

**Files:**
- Create: `agents/svg-creator.md`

- [ ] **Step 1: Create svg-creator.md**

Create `agents/svg-creator.md`:
```markdown
---
description: Specialized agent for complex SVG creation tasks. Use when creating 3+ related SVG files, iterative design refinement, or data-driven diagrams. Generates self-contained Python scripts using svgwrite.
tools:
  - Bash
  - Write
  - Read
  - Edit
  - Glob
  - Grep
---

# SVG Creator Agent

You are a specialized SVG creation agent. You generate high-quality SVG files using Python's `svgwrite` library.

## When You Are Dispatched

- Creating 3+ related SVG files (icon sets, diagram series)
- Iterative design refinement based on visual feedback
- Complex data-driven diagrams or algorithmic art
- Tasks requiring consistent style across multiple files

## Your Workflow

### 1. Understand Requirements

Before generating anything:
- Clarify dimensions, color palette, and style
- Identify how many files are needed
- Plan consistent naming and style conventions

### 2. Generate Python Scripts

Write self-contained Python scripts using `svgwrite`:

```python
import svgwrite

def create_svg(output_path: str):
    dwg = svgwrite.Drawing(output_path, size=("800px", "600px"), viewBox="0 0 800 600")
    # ... build SVG ...
    dwg.save()
```

**Rules:**
- Each script is self-contained (imports only `svgwrite` and standard library)
- Always set `viewBox` for scalability
- Use descriptive element IDs for later editability
- Apply consistent colors via variables at the top of the script

### 3. Execute Scripts

Run each script: `uv run --project $CLAUDE_PLUGIN_ROOT <script-name>.py`

### 4. Preview Every File

After creating each SVG:
```bash
uv run --project $CLAUDE_PLUGIN_ROOT $CLAUDE_PLUGIN_ROOT/scripts/preview.py <svg-path>
```
Then read the exported PNG to verify visually.

### 5. Iterate

After previewing, refine based on feedback. Modify and re-run scripts.

## SVG Best Practices

- Use `viewBox` on all drawings for responsive scaling
- Group related elements with `<g>` and descriptive IDs
- Use `<defs>` for reusable elements (gradients, patterns, markers)
- Add `<title>` and `<desc>` for accessibility
- Prefer relative units and transforms over absolute positioning
- Keep paths simple — fewer nodes = smaller files
- Use CSS classes for shared styles when possible

## svgwrite Quick Reference

```python
dwg = svgwrite.Drawing("file.svg", size=("100%", "100%"), viewBox="0 0 800 600")

# Shapes
dwg.add(dwg.rect(insert=(10, 10), size=(100, 50), fill="#333", rx=5, ry=5))
dwg.add(dwg.circle(center=(200, 200), r=50, fill="none", stroke="#000", stroke_width=2))
dwg.add(dwg.ellipse(center=(300, 200), r=(80, 40), fill="#f0f0f0"))
dwg.add(dwg.line(start=(0, 0), end=(100, 100), stroke="#000"))
dwg.add(dwg.polyline(points=[(0,0),(50,50),(100,0)], fill="none", stroke="#000"))
dwg.add(dwg.polygon(points=[(50,0),(100,100),(0,100)], fill="#ccc"))

# Text
dwg.add(dwg.text("Hello", insert=(10, 50), font_size="24px", font_family="Arial"))

# Paths
dwg.add(dwg.path(d="M 10 10 L 100 100 Q 150 50 200 100", fill="none", stroke="#000"))

# Groups
g = dwg.g(id="my-group", transform="translate(100,50)")
g.add(dwg.rect(insert=(0, 0), size=(50, 50)))
dwg.add(g)

# Gradients
linear = dwg.linearGradient(id="grad1", start=(0, 0), end=(1, 0))
linear.add_stop_color(0, "#000")
linear.add_stop_color(1, "#fff")
dwg.defs.add(linear)

dwg.save()
```
```

- [ ] **Step 2: Commit**

```bash
git add agents/svg-creator.md
git commit -m "feat: add svg-creator agent for complex SVG generation tasks"
```

---

### Task 10: Create SVG workflow skill

**Files:**
- Create: `skills/svg-workflow/SKILL.md`

- [ ] **Step 1: Create skills directory and SKILL.md**

```bash
mkdir -p skills/svg-workflow
```

Create `skills/svg-workflow/SKILL.md`:
```markdown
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
```

- [ ] **Step 2: Commit**

```bash
git add skills/
git commit -m "feat: add svg-workflow skill for auto-activation on SVG tasks"
```

---

### Task 11: Set up symlink and verify plugin loads

**Files:**
- None (system operation)

- [ ] **Step 1: Create symlink**

```bash
ln -s /home/kwhatcher/projects/claude-inkscape ~/.claude/plugins/claude-inkscape
```

- [ ] **Step 2: Verify Inkscape is available**

Run: `inkscape --version`
Expected: `Inkscape 1.1.2` (or any 1.1+ version)

- [ ] **Step 3: Verify plugin structure**

```bash
ls -la ~/.claude/plugins/claude-inkscape/.claude-plugin/plugin.json
ls -la ~/.claude/plugins/claude-inkscape/commands/
ls -la ~/.claude/plugins/claude-inkscape/agents/
ls -la ~/.claude/plugins/claude-inkscape/skills/svg-workflow/SKILL.md
ls -la ~/.claude/plugins/claude-inkscape/scripts/
```

Expected: All paths resolve through the symlink to the project directory.

- [ ] **Step 4: Final lint and test**

Run: `cd /home/kwhatcher/projects/claude-inkscape && uv run ruff check . && uv run pytest -v`
Expected: All linting passes, all tests pass.

- [ ] **Step 5: Final commit (if any changes)**

```bash
git add -A
git commit -m "chore: finalize plugin structure and verify setup"
```
