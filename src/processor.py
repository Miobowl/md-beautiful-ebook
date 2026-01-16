"""Document processor - orchestrates parsing and exporting."""
import re
from pathlib import Path
from src.parser.obsidian import ObsidianParser
from src.renderer.html import HTMLRenderer
from src.exporter.pdf import PDFExporter
from src.exporter.epub import EPUBExporter


class DocumentProcessor:
    """Process markdown files to ebook formats."""

    def __init__(self):
        """Initialize processor with components."""
        self.parser = ObsidianParser()
        self.renderer = HTMLRenderer()
        self.pdf_exporter = PDFExporter()
        self.epub_exporter = EPUBExporter()

    def process_files(
        self,
        files: list[Path],
        title: str = "Untitled",
        author: str = "",
    ) -> dict:
        """Process markdown files to HTML with metadata.

        Args:
            files: List of markdown file paths.
            title: Document title.
            author: Author name.

        Returns:
            Dict with 'html', 'toc', 'chapters', and 'toc_html'.
        """
        chapters = [self._process_chapter(f, author) for f in files]
        toc = [
            {"title": c["title"], "anchor": c["anchor"], "level": 0}
            for c in chapters
        ]

        # Combine chapters with page breaks
        combined_html = '\n<div class="page-break"></div>\n'.join(
            c["html"] for c in chapters
        )
        full_html = self.renderer.render(
            content=combined_html,
            title=title,
            author=author,
            toc=toc,
        )

        # Create TOC-only HTML for separate PDF export
        toc_html = self.renderer.render(
            content="",
            title=title,
            author=author,
            toc=toc,
        )

        return {
            "html": full_html,
            "toc": toc,
            "toc_html": toc_html,
            "chapters": chapters,
        }

    def export_pdf(
        self,
        files: list[Path],
        output_path: Path,
        title: str = "Untitled",
        author: str = "",
    ) -> None:
        """Export markdown files to PDF.

        Args:
            files: List of markdown file paths.
            output_path: Output PDF path.
            title: Book title.
            author: Author name.
        """
        result = self.process_files(files, title, author)

        # Single export with combined HTML (font embedded only once)
        self.pdf_exporter.export(result["html"], output_path)

    def export_epub(
        self,
        files: list[Path],
        output_path: Path,
        title: str = "Untitled",
        author: str = "",
    ) -> None:
        """Export markdown files to EPUB.

        Args:
            files: List of markdown file paths.
            output_path: Output EPUB path.
            title: Book title.
            author: Author name.
        """
        result = self.process_files(files, title, author)
        self.epub_exporter.export(
            chapters=result["chapters"],
            output_path=output_path,
            title=title,
            author=author,
        )

    def _process_chapter(self, file_path: Path, author: str) -> dict:
        """Process a single chapter file.

        Args:
            file_path: Path to the markdown file.
            author: Author name for metadata.

        Returns:
            Dict with chapter data including title, content, html, full_html, anchor.
        """
        content = file_path.read_text(encoding="utf-8")
        metadata, html = self.parser.parse_with_metadata(content)

        chapter_title = metadata.get("title", file_path.stem)
        anchor = self._make_anchor(chapter_title)
        chapter_html = f'<section id="{anchor}">\n{html}\n</section>'

        return {
            "title": chapter_title,
            "anchor": anchor,
            "content": html,
            "html": chapter_html,
            "full_html": self.renderer.render(
                content=chapter_html,
                title=chapter_title,
                author=author,
                toc=None,
            ),
        }

    def _make_anchor(self, text: str) -> str:
        """Create URL-safe anchor from text."""
        anchor = re.sub(r'[^\w\s-]', '', text.lower())
        return re.sub(r'[\s]+', '-', anchor)
