import os
import tempfile

from scripts.svg_utils import ensure_screenshots_dir, get_output_path, validate_svg_file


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
