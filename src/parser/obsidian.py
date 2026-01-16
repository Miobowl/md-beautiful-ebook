"""Obsidian-flavored Markdown parser."""
import re
from markdown_it import MarkdownIt


class ObsidianParser:
    """Parse Obsidian-flavored Markdown to HTML."""

    def __init__(self):
        """Initialize parser with Obsidian extensions."""
        self.md = MarkdownIt("commonmark", {"html": True})
        self.md.enable("table")
        self.md.enable("strikethrough")

    def parse(self, text: str) -> str:
        """Parse Obsidian markdown to HTML.

        Args:
            text: Markdown text with Obsidian syntax.

        Returns:
            HTML string.
        """
        # Pre-process Obsidian syntax
        text = self._process_highlights(text)
        text = self._process_wikilinks(text)

        return self.md.render(text)

    def _process_highlights(self, text: str) -> str:
        """Convert ==highlight== to <mark> tags."""
        pattern = r"==([^=]+)=="
        return re.sub(pattern, r"<mark>\1</mark>", text)

    def _process_wikilinks(self, text: str) -> str:
        """Convert [[link]] and [[link|alias]] to plain text."""
        # Handle [[link|alias]] - use alias
        pattern_alias = r"\[\[([^\]|]+)\|([^\]]+)\]\]"
        text = re.sub(pattern_alias, r"\2", text)

        # Handle [[link]] - use link text
        pattern_simple = r"\[\[([^\]]+)\]\]"
        text = re.sub(pattern_simple, r"\1", text)

        return text
