"""Tests for Markdown parser."""
import pytest
from src.parser.markdown import MarkdownParser


class TestMarkdownParser:
    """Test basic markdown parsing."""

    def test_parse_heading(self):
        """Test parsing headings."""
        parser = MarkdownParser()
        result = parser.parse("# Hello World")
        assert "<h1>" in result
        assert "Hello World" in result

    def test_parse_paragraph(self):
        """Test parsing paragraphs."""
        parser = MarkdownParser()
        result = parser.parse("This is a paragraph.")
        assert "<p>" in result
        assert "This is a paragraph." in result

    def test_parse_code_block(self):
        """Test parsing code blocks."""
        parser = MarkdownParser()
        md = "```python\nprint('hello')\n```"
        result = parser.parse(md)
        assert "<pre>" in result or "<code>" in result
        assert "print" in result

    def test_parse_list(self):
        """Test parsing lists."""
        parser = MarkdownParser()
        md = "- item 1\n- item 2"
        result = parser.parse(md)
        assert "<ul>" in result
        assert "<li>" in result
