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
