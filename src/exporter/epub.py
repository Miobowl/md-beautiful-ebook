"""EPUB exporter using ebooklib."""
from pathlib import Path
from ebooklib import epub


class EPUBExporter:
    """Export content to EPUB format."""

    def __init__(self):
        """Initialize EPUB exporter."""
        self.css_content = """
body {
    font-family: serif;
    font-size: 1em;
    line-height: 1.7;
}
h1, h2, h3 { font-weight: bold; }
p { margin: 0.8em 0; text-align: justify; }
code { font-family: monospace; background: #f5f5f5; padding: 0.1em 0.3em; }
pre { background: #f5f5f5; padding: 1em; overflow-x: auto; }
mark { background: #F0DFA0; }
.callout { margin: 1em 0; padding: 1em; border-left: 3px solid #ccc; }
"""

    def export(
        self,
        chapters: list[dict],
        output_path: Path | str,
        title: str = "Untitled",
        author: str = "",
        language: str = "zh-CN",
    ) -> None:
        """Export chapters to EPUB.

        Args:
            chapters: List of chapter dicts with 'title' and 'content'.
            output_path: Path for output EPUB file.
            title: Book title.
            author: Author name.
            language: Language code.
        """
        book = epub.EpubBook()

        # Set metadata
        book.set_identifier(f"md2ebook-{hash(title)}")
        book.set_title(title)
        book.set_language(language)
        if author:
            book.add_author(author)

        # Add CSS
        css = epub.EpubItem(
            uid="style",
            file_name="style/main.css",
            media_type="text/css",
            content=self.css_content,
        )
        book.add_item(css)

        # Add chapters
        epub_chapters = []
        for i, chapter in enumerate(chapters):
            c = epub.EpubHtml(
                title=chapter["title"],
                file_name=f"chapter_{i+1}.xhtml",
                lang=language,
            )
            c.content = f"""
<html>
<head>
    <title>{chapter['title']}</title>
    <link rel="stylesheet" href="style/main.css" type="text/css"/>
</head>
<body>
<h1>{chapter['title']}</h1>
{chapter['content']}
</body>
</html>
"""
            c.add_item(css)
            book.add_item(c)
            epub_chapters.append(c)

        # Add navigation
        book.toc = tuple(epub_chapters)
        book.spine = ["nav"] + epub_chapters

        # Add required NCX and Nav
        book.add_item(epub.EpubNcx())
        book.add_item(epub.EpubNav())

        # Write EPUB
        epub.write_epub(str(output_path), book)
