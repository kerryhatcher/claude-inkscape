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
├── LICENSE
└── README.md
```

## Plugin Manifest

```json
{
  "name": "inkscape",
  "version": "0.1.0",
  "description": "Interact with Inkscape for SVG creation, conversion, editing, and batch processing"
}
```

## Python Dependencies

Managed via `uv`:
- `svgwrite` — primary SVG creation library
- `lxml` — parsing and editing existing SVGs

## Commands

### /inkscape:create

Takes a natural language description. Claude generates a Python script using `svgwrite`, runs it with `uv run`, then auto-previews.

**Flow**: Description -> Python script -> `uv run` script -> SVG file -> Inkscape CLI exports PNG -> Playwright displays preview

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
- Generates Python scripts using `svgwrite`
- Iterates on designs based on preview feedback
- Knows SVG best practices (viewBox, proper scaling, accessible markup)
- Can create multiple related files in one session

**Dispatch criteria**: Claude uses this agent for complex creation tasks. Simple single-file creation stays in the `/inkscape:create` command flow.

## SVG Workflow Skill

**Auto-activates when**: Claude detects SVG files, mentions of Inkscape, or design/graphics work.

**Provides**:
- Inkscape CLI reference (common flags, actions, export options)
- SVG generation patterns and best practices
- Reminder to auto-preview after any SVG creation or modification
- Knowledge of the plugin's Python utilities

## Preview System

`scripts/preview.py` — shared by all commands:

1. Takes an SVG file path as input
2. Exports to PNG via `inkscape --export-type=png --export-dpi=150`
3. Saves PNG to `screenshots/` directory (gitignored)
4. Displays via Playwright MCP snapshot/screenshot

Runs after every create, convert (when output is visual), and edit operation.

## Environment

- Inkscape 1.1.2 installed at system level
- Python managed via `uv` (never system Python)
- Plugin symlinked: `ln -s /home/kwhatcher/projects/claude-inkscape ~/.claude/plugins/claude-inkscape`

## Key Design Decisions

- **svgwrite for creation**: Lightweight, clean API, produces standard SVG — best fit for programmatic generation
- **lxml for editing**: Powerful XML manipulation for modifying existing SVGs
- **Inkscape CLI for conversion/queries**: Leverages Inkscape's native format support and rendering engine
- **Auto-preview always on**: Every creation/modification triggers PNG export and Playwright display
- **Command-centric approach**: Explicit, discoverable commands with a skill for ambient awareness
