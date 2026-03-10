# Inkscape Plugin Design

## Overview

A Claude Code plugin for interacting with Inkscape, focused primarily on programmatic SVG creation via Python, with full support for format conversion, SVG editing, batch processing, and CLI operations.

Developed in `/home/kwhatcher/projects/claude-inkscape/` and symlinked to `~/.claude/plugins/claude-inkscape` for local use.

## Plugin Structure

```
claude-inkscape/
├── .claude-plugin/
│   └── plugin.json
├── commands/
│   ├── create.md          # /inkscape:create
│   ├── convert.md         # /inkscape:convert
│   ├── edit.md            # /inkscape:edit
│   ├── batch.md           # /inkscape:batch
│   └── info.md            # /inkscape:info
├── agents/
│   └── svg-creator.md     # Specialized SVG creation agent
├── skills/
│   └── svg-workflow/
│       └── SKILL.md       # Auto-activates on SVG-related work
├── scripts/
│   ├── preview.py         # Export PNG + display via Playwright
│   ├── create_svg.py      # SVG generation utilities
│   └── svg_utils.py       # Shared helpers (file validation, path resolution)
├── pyproject.toml          # uv-managed Python dependencies (svgwrite, lxml)
├── CLAUDE.md               # Project-specific instructions
├── .gitignore
├── LICENSE
└── README.md
```

## Plugin Manifest

```json
{
  "name": "inkscape",
  "version": "0.1.0",
  "description": "Interact with Inkscape for SVG creation, conversion, editing, and batch processing",
  "author": {
    "name": "kwhatcher"
  },
  "license": "MIT",
  "keywords": ["inkscape", "svg", "graphics", "conversion", "design"]
}
```

## Python Environment & Script Execution

Managed via `uv` with `pyproject.toml` at the plugin root.

**Dependencies**:
- `svgwrite` — primary SVG creation library
- `lxml` — parsing and editing existing SVGs

**Execution model**: All Python scripts must run in the plugin's own uv environment, not the user's project. Commands and agents use `$CLAUDE_PLUGIN_ROOT` to reference the plugin directory:

```bash
uv run --project $CLAUDE_PLUGIN_ROOT $CLAUDE_PLUGIN_ROOT/scripts/preview.py <args>
```

**Generated scripts** (from `/inkscape:create`): Claude writes a self-contained Python script to a temp file in the user's CWD. The script is executed via `uv run --project $CLAUDE_PLUGIN_ROOT <script>`, which gives it access to `svgwrite` and `lxml` from the plugin's environment. The generated script does NOT import from the plugin's `scripts/` utilities — it is fully standalone.

## Commands

### /inkscape:create

Takes a natural language description. Claude generates a self-contained Python script using `svgwrite`, runs it with `uv run --project $CLAUDE_PLUGIN_ROOT`, then auto-previews.

**Flow**: Description -> Python script (temp file) -> `uv run --project $CLAUDE_PLUGIN_ROOT` script -> SVG file in CWD -> Preview

### /inkscape:convert

Converts between formats using Inkscape CLI. Supports: SVG, PNG, PDF, EPS, PS, EMF, WMF, XAML.

**Inputs**: Source file, target format, optional DPI/dimensions.

**Flow**: Validate input -> `inkscape --export-type=<fmt> --export-filename=<out> <in>` -> Preview if output is an image

### /inkscape:edit

Modify an existing SVG — change colors, text, transforms, layers, combine elements. Uses `lxml` for XML-level edits, Inkscape CLI actions for operations like `object-to-path`, alignment, etc.

**Flow**: Read SVG -> Parse with lxml or route to Inkscape CLI action -> Save -> Auto-preview

### /inkscape:batch

Process multiple files with consistent operations (e.g., "convert all SVGs in `./icons/` to 64x64 PNGs").

**Flow**: Glob input files -> Apply operation to each -> Report results with count/errors

### /inkscape:info

Query SVG metadata — dimensions, object IDs, bounding boxes, layers. Uses Inkscape's `--query-*` flags.

**Flow**: `inkscape --query-all <file>` or `--query-width/height` -> Formatted output

## SVG Creator Agent

Handles complex, multi-step SVG creation tasks (e.g., "create a set of matching icons" or "build a flowchart from this data").

**Capabilities**:
- Generates self-contained Python scripts using `svgwrite`
- Iterates on designs based on preview feedback
- Knows SVG best practices (viewBox, proper scaling, accessible markup)
- Can create multiple related files in one session

**Dispatch criteria**: The agent is dispatched when:
- The task requires creating 3+ related SVG files
- The task involves iterative design refinement
- The creation requires complex logic (data-driven diagrams, algorithmic art)

Simple single-file creation stays in the `/inkscape:create` command flow.

## SVG Workflow Skill

**Auto-activates when**: Claude detects SVG files, mentions of Inkscape, or design/graphics work.

**SKILL.md frontmatter**:
```yaml
---
name: svg-workflow
description: Use when working with SVG files, Inkscape, or graphic design tasks. Provides Inkscape CLI reference, SVG generation patterns, and auto-preview workflow.
version: 0.1.0
---
```

**Provides**:
- Inkscape CLI reference (common flags, actions, export options)
- SVG generation patterns and best practices
- Reminder to auto-preview after any SVG creation or modification
- Knowledge of the plugin's Python utilities and how to invoke them

## Preview System

`scripts/preview.py` — shared by all commands:

1. Takes an SVG file path as input
2. Validates the file exists and is valid SVG
3. Exports to PNG via `inkscape --export-type=png --export-dpi=150 --export-filename=<out> <in>`
4. Saves PNG to `screenshots/` directory in the user's project root (gitignored)
5. Displays via Playwright MCP screenshot
6. Falls back to reporting the PNG file path if Playwright is unavailable

**Error handling**:
- If `inkscape` is not in PATH: report error with installation instructions
- If SVG is malformed: report Inkscape's error output
- If Playwright MCP is unavailable: gracefully degrade to printing the PNG path
- If `screenshots/` doesn't exist: create it automatically

**Invocation**: `uv run --project $CLAUDE_PLUGIN_ROOT $CLAUDE_PLUGIN_ROOT/scripts/preview.py <svg-path>`

## Installation

**For local development**:
```bash
ln -s /home/kwhatcher/projects/claude-inkscape ~/.claude/plugins/claude-inkscape
```

**First-time setup** (install Python dependencies):
```bash
cd /home/kwhatcher/projects/claude-inkscape
uv sync
```

## Environment

- Inkscape 1.1.2 (targets 1.1+ CLI interface with `--export-type`, `--actions`)
- Python managed via `uv` (never system Python)
- All scripts reference plugin root via `$CLAUDE_PLUGIN_ROOT`

## Key Design Decisions

- **svgwrite for creation**: Lightweight, clean API, produces standard SVG — best fit for programmatic generation
- **lxml for editing**: Powerful XML manipulation for modifying existing SVGs
- **Inkscape CLI for conversion/queries**: Leverages Inkscape's native format support and rendering engine
- **Auto-preview always on**: Every creation/modification triggers PNG export and Playwright display, with graceful fallback
- **Command-centric approach**: Explicit, discoverable commands with a skill for ambient awareness
- **Plugin-scoped uv environment**: Scripts run via `uv run --project $CLAUDE_PLUGIN_ROOT` to isolate dependencies from user projects
- **Self-contained generated scripts**: Created scripts don't import plugin internals, making them portable and debuggable
