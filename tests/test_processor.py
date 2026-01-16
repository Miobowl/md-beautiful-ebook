"""Tests for document processor."""
import pytest
from pathlib import Path
from src.processor import DocumentProcessor


class TestDocumentProcessor:
    """Test document processing pipeline."""

    @pytest.fixture
    def processor(self):
        """Create processor instance."""
        return DocumentProcessor()

    @pytest.fixture
    def sample_md_files(self, tmp_path):
        """Create sample markdown files."""
        (tmp_path / "01-intro.md").write_text(
            "---\ntitle: Introduction\n---\n# Introduction\nWelcome!",
            encoding="utf-8"
        )
        (tmp_path / "02-chapter.md").write_text(
            "# Chapter 1\nContent here with ==highlight==.",
            encoding="utf-8"
        )
        return [
            tmp_path / "01-intro.md",
            tmp_path / "02-chapter.md",
        ]

    def test_process_files_to_html(self, processor, sample_md_files):
        """Test processing files to HTML."""
        result = processor.process_files(sample_md_files)
        assert "Introduction" in result["html"]
        assert "Chapter 1" in result["html"]
        assert "<mark>" in result["html"]

    def test_process_extracts_toc(self, processor, sample_md_files):
        """Test TOC extraction."""
        result = processor.process_files(sample_md_files)
        toc = result["toc"]
        assert len(toc) >= 2
        assert any("Introduction" in entry["title"] for entry in toc)

    def test_export_to_pdf(self, processor, sample_md_files, tmp_path):
        """Test exporting to PDF."""
        output = tmp_path / "output.pdf"
        processor.export_pdf(sample_md_files, output, title="Test Book")
        assert output.exists()

    def test_export_to_epub(self, processor, sample_md_files, tmp_path):
        """Test exporting to EPUB."""
        output = tmp_path / "output.epub"
        processor.export_epub(sample_md_files, output, title="Test Book")
        assert output.exists()
