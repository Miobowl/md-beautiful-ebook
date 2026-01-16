"""Tests for EPUB exporter."""
import pytest
from pathlib import Path
import zipfile
from src.exporter.epub import EPUBExporter


class TestEPUBExporter:
    """Test EPUB generation."""

    @pytest.fixture
    def exporter(self):
        """Create EPUB exporter instance."""
        return EPUBExporter()

    def test_export_creates_file(self, exporter, tmp_path):
        """Test that export creates an EPUB file."""
        chapters = [
            {"title": "Chapter 1", "content": "<p>Content 1</p>"},
            {"title": "Chapter 2", "content": "<p>Content 2</p>"},
        ]
        output_path = tmp_path / "test.epub"

        exporter.export(
            chapters=chapters,
            output_path=output_path,
            title="Test Book",
            author="Test Author",
        )

        assert output_path.exists()
        # Verify it's a valid EPUB (zip file)
        assert zipfile.is_zipfile(output_path)

    def test_export_contains_chapters(self, exporter, tmp_path):
        """Test that EPUB contains chapter content."""
        chapters = [
            {"title": "Introduction", "content": "<p>Welcome</p>"},
        ]
        output_path = tmp_path / "book.epub"

        exporter.export(
            chapters=chapters,
            output_path=output_path,
            title="My Book",
        )

        # Check EPUB contents
        with zipfile.ZipFile(output_path) as zf:
            names = zf.namelist()
            # Should contain EPUB structure
            assert any("content" in n.lower() or "xhtml" in n.lower() for n in names)
