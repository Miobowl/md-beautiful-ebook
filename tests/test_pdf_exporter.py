"""Tests for PDF exporter."""
import pytest
from pathlib import Path
from src.exporter.pdf import PDFExporter


class TestPDFExporter:
    """Test PDF generation."""

    @pytest.fixture
    def exporter(self):
        """Create PDF exporter instance."""
        return PDFExporter()

    @pytest.fixture
    def sample_html(self):
        """Sample HTML for testing."""
        return """<!DOCTYPE html>
<html><head><title>Test</title></head>
<body><h1>Hello World</h1><p>Test content</p></body>
</html>"""

    def test_export_creates_file(self, exporter, sample_html, tmp_path):
        """Test that export creates a PDF file."""
        output_path = tmp_path / "test.pdf"
        exporter.export(sample_html, output_path)
        assert output_path.exists()
        assert output_path.stat().st_size > 0

    def test_export_with_custom_size(self, exporter, sample_html, tmp_path):
        """Test export with custom page size."""
        output_path = tmp_path / "custom.pdf"
        exporter.export(
            sample_html,
            output_path,
            width="6in",
            height="8.5in"
        )
        assert output_path.exists()
