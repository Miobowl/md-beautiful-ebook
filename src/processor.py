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
        chapters = []
        toc = []

        for file_path in files:
            content = file_path.read_text(encoding="utf-8")
            metadata, html = self.parser.parse_with_metadata(content)

            chapter_title = metadata.get("title", file_path.stem)
            anchor = self._make_anchor(chapter_title)

            # Wrap chapter with anchor
            chapter_html = f'<section id="{anchor}">\n{html}\n</section>'

            # Create full standalone HTML for this chapter (for PDF with header)
            chapter_full_html = self.renderer.render(
                content=chapter_html,
                title=chapter_title,
                author=author,
                toc=None,  # No TOC in individual chapters
            )

            chapters.append({
                "title": chapter_title,
                "content": html,
                "html": chapter_html,
                "full_html": chapter_full_html,
            })

            # Add to TOC (only document titles, not sub-headings)
            toc.append({
                "title": chapter_title,
                "anchor": anchor,
                "level": 0,
            })

        # Combine all chapters with page breaks between them
        chapter_parts = []
        for i, chapter in enumerate(chapters):
            if i > 0:
                # Add page break before each chapter (except the first)
                chapter_parts.append('<div class="page-break"></div>')
            chapter_parts.append(chapter["html"])
        combined_html = "\n".join(chapter_parts)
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

    def _make_anchor(self, text: str) -> str:
        """Create URL-safe anchor from text."""
        anchor = re.sub(r'[^\w\s-]', '', text.lower())
        return re.sub(r'[\s]+', '-', anchor)
