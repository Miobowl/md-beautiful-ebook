"""HTML document renderer."""
from pathlib import Path


class HTMLRenderer:
    """Render HTML documents with Flexoki styling."""

    def __init__(self):
        """Initialize renderer with default styles."""
        self.styles_dir = Path(__file__).parent / "styles"

    def _load_styles(self) -> str:
        """Load CSS styles."""
        css_path = self.styles_dir / "flexoki.css"
        if css_path.exists():
            return css_path.read_text(encoding="utf-8")
        return ""

    def render(
        self,
        content: str,
        title: str = "Untitled",
        author: str = "",
        toc: list[dict] | None = None,
    ) -> str:
        """Render complete HTML document.

        Args:
            content: HTML content body.
            title: Document title.
            author: Author name.
            toc: Table of contents entries.

        Returns:
            Complete HTML document string.
        """
        styles = self._load_styles()
        toc_html = self._render_toc(toc) if toc else ""

        return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    {f'<meta name="author" content="{author}">' if author else ''}
    <style>
{styles}
    </style>
</head>
<body>
{toc_html}
{content}
</body>
</html>"""

    def _render_toc(self, toc: list[dict]) -> str:
        """Render table of contents HTML."""
        if not toc:
            return ""

        items = [self._render_toc_item(entry) for entry in toc]

        return f"""<nav class="toc">
<h2>目 录</h2>
<ul>
{''.join(items)}
</ul>
</nav>
<div class="page-break"></div>"""

    def _render_toc_item(self, entry: dict) -> str:
        """Render a single TOC entry."""
        title = entry.get("title", "")
        anchor = entry.get("anchor", "")
        page = entry.get("page", "")
        indent = entry.get("level", 0) * 20

        return (
            f'<li style="margin-left: {indent}px;">'
            f'<a href="#{anchor}">'
            f'<span>{title}</span>'
            f'<span class="page-num">{page}</span>'
            f'</a></li>'
        )
