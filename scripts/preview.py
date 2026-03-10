"""Preview SVG files by exporting to PNG via Inkscape CLI."""

import sys
from pathlib import Path

from scripts.svg_utils import ensure_screenshots_dir, run_inkscape, validate_svg_file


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
