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
