"""Markdown parser using markdown-it-py."""
from markdown_it import MarkdownIt


class MarkdownParser:
    """Parse Markdown to HTML."""

    def __init__(self):
        """Initialize parser with common extensions."""
        self.md = MarkdownIt("commonmark", {"html": True})
        self.md.enable("table")
        self.md.enable("strikethrough")

    def parse(self, text: str) -> str:
        """Parse markdown text to HTML.

        Args:
            text: Markdown text to parse.

        Returns:
            HTML string.
        """
        return self.md.render(text)
