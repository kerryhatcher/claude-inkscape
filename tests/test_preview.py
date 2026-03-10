import os
import tempfile
from unittest.mock import MagicMock, patch

from scripts.preview import export_svg_to_png, preview_svg

SAMPLE_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100">'
    '<rect width="100" height="100" fill="red"/></svg>'
)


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
