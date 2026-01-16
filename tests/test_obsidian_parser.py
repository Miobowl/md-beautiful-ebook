"""Tests for Obsidian syntax extensions."""
import pytest
from src.parser.obsidian import ObsidianParser


class TestHighlight:
    """Test highlight syntax ==text==."""

    def test_parse_highlight(self):
        """Test basic highlight."""
        parser = ObsidianParser()
        result = parser.parse("This is ==highlighted== text.")
        assert "<mark>" in result
        assert "highlighted" in result

    def test_parse_multiple_highlights(self):
        """Test multiple highlights in one line."""
        parser = ObsidianParser()
        result = parser.parse("==one== and ==two==")
        assert result.count("<mark>") == 2


class TestWikilinks:
    """Test wikilink syntax [[link]]."""

    def test_parse_wikilink(self):
        """Test basic wikilink converts to text."""
        parser = ObsidianParser()
        result = parser.parse("See [[My Note]] for details.")
        assert "My Note" in result
        assert "[[" not in result

    def test_parse_wikilink_with_alias(self):
        """Test wikilink with display alias."""
        parser = ObsidianParser()
        result = parser.parse("See [[My Note|custom text]] here.")
        assert "custom text" in result
        assert "My Note" not in result


class TestCallouts:
    """Test callout syntax > [!type]."""

    def test_parse_note_callout(self):
        """Test note callout."""
        parser = ObsidianParser()
        md = "> [!note] Title\n> Content here"
        result = parser.parse(md)
        assert 'class="callout callout-note"' in result
        assert "Title" in result
        assert "Content here" in result

    def test_parse_warning_callout(self):
        """Test warning callout."""
        parser = ObsidianParser()
        md = "> [!warning]\n> Be careful!"
        result = parser.parse(md)
        assert 'callout-warning' in result

    def test_parse_tip_callout(self):
        """Test tip callout."""
        parser = ObsidianParser()
        md = "> [!tip] Pro tip\n> This is helpful"
        result = parser.parse(md)
        assert 'callout-tip' in result


class TestFrontmatter:
    """Test YAML frontmatter parsing."""

    def test_extract_frontmatter(self):
        """Test extracting frontmatter metadata."""
        parser = ObsidianParser()
        md = """---
title: My Document
author: John Doe
---

# Content here"""
        metadata, content = parser.parse_with_metadata(md)
        assert metadata["title"] == "My Document"
        assert metadata["author"] == "John Doe"
        assert "---" not in content
        assert "Content here" in content

    def test_no_frontmatter(self):
        """Test document without frontmatter."""
        parser = ObsidianParser()
        md = "# Just content"
        metadata, content = parser.parse_with_metadata(md)
        assert metadata == {}
        assert "Just content" in content
