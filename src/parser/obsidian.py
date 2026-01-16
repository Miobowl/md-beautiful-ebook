"""Obsidian-flavored Markdown parser."""
import re
import yaml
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
        text = self._process_callouts(text)
        text = self._process_highlights(text)
        text = self._process_wikilinks(text)

        return self.md.render(text)

    def parse_with_metadata(self, text: str) -> tuple[dict, str]:
        """Parse markdown and extract frontmatter metadata.

        Args:
            text: Markdown text possibly with YAML frontmatter.

        Returns:
            Tuple of (metadata dict, HTML content).
        """
        metadata = {}
        content = text

        # Check for frontmatter
        if text.startswith('---'):
            parts = text.split('---', 2)
            if len(parts) >= 3:
                try:
                    metadata = yaml.safe_load(parts[1]) or {}
                except yaml.YAMLError:
                    metadata = {}
                content = parts[2].strip()

        html = self.parse(content)
        return metadata, html

    def _process_callouts(self, text: str) -> str:
        """Convert > [!type] callouts to styled divs."""
        lines = text.split('\n')
        result = []
        i = 0

        while i < len(lines):
            line = lines[i]
            # Match callout start: > [!type] optional title
            match = re.match(r'^>\s*\[!(\w+)\]\s*(.*)?$', line)

            if match:
                callout_type = match.group(1).lower()
                title = match.group(2) or callout_type.capitalize()

                # Collect callout content
                content_lines = []
                i += 1
                while i < len(lines) and lines[i].startswith('>'):
                    content = lines[i][1:].strip()
                    if content:
                        content_lines.append(content)
                    i += 1

                content_html = '<br>'.join(content_lines)
                callout_html = (
                    f'<div class="callout callout-{callout_type}">'
                    f'<div class="callout-title">{title}</div>'
                    f'<div class="callout-content">{content_html}</div>'
                    f'</div>'
                )
                result.append(callout_html)
            else:
                result.append(line)
                i += 1

        return '\n'.join(result)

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
