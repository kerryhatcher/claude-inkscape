"""Shared utility functions for the Inkscape plugin."""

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
        raise FileNotFoundError("Inkscape not found in PATH. Install from https://inkscape.org/release/")
    return subprocess.run(
        [inkscape, *args],
        capture_output=True,
        text=True,
        timeout=timeout,
    )
