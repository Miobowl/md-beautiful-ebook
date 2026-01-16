"""PDF exporter using Playwright."""
import os
import sys
import tempfile
import multiprocessing
from pathlib import Path
import pikepdf


def _setup_playwright_browsers():
    """Setup Playwright browsers path for packaged app."""
    # Check if running in PyInstaller bundle
    if getattr(sys, 'frozen', False):
        # Running in packaged app
        base_path = Path(sys._MEIPASS)
        browsers_path = base_path / 'ms-playwright'
        if browsers_path.exists():
            os.environ['PLAYWRIGHT_BROWSERS_PATH'] = str(browsers_path)


def _run_playwright_export(html_path: str, output_path: str, width: str, height: str,
                           margin: dict) -> None:
    """Standalone function to run Playwright PDF export (called in subprocess)."""
    # Re-setup browsers path in child process
    _setup_playwright_browsers()

    from playwright.sync_api import sync_playwright

    # Read HTML from file
    with open(html_path, 'r', encoding='utf-8') as f:
        html = f.read()

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.set_content(html, wait_until="networkidle")
        page.pdf(
            path=output_path,
            width=width,
            height=height,
            margin=margin,
            print_background=True,
            display_header_footer=True,
            header_template="<span></span>",
            footer_template="""
                <div style="font-size: 9pt; text-align: center; width: 100%; color: #6F6E69;">
                    <span class="pageNumber"></span>
                </div>
            """,
        )
        browser.close()


class PDFExporter:
    """Export HTML to PDF using Playwright."""

    def __init__(self):
        """Initialize PDF exporter."""
        _setup_playwright_browsers()
        self.default_width = "6in"
        self.default_height = "8.5in"
        self.default_margin = {
            "top": "0.4in",
            "bottom": "0.5in",
            "left": "0.25in",
            "right": "0.25in",
        }

    def export(
        self,
        html: str,
        output_path: Path | str,
        width: str | None = None,
        height: str | None = None,
    ) -> None:
        """Export HTML to PDF."""
        self._export_in_subprocess(
            html,
            Path(output_path),
            width or self.default_width,
            height or self.default_height,
        )
        self._compress_pdf(Path(output_path))


    def _export_in_subprocess(
        self,
        html: str,
        output_path: Path,
        width: str,
        height: str,
    ) -> None:
        """Run Playwright export in a subprocess to avoid thread issues."""
        # Write HTML to temp file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.html', delete=False, encoding='utf-8') as f:
            f.write(html)
            html_path = f.name

        try:
            # Use multiprocessing to run Playwright export
            process = multiprocessing.Process(
                target=_run_playwright_export,
                args=(html_path, str(output_path), width, height, self.default_margin)
            )
            process.start()
            process.join()

            if process.exitcode != 0:
                raise RuntimeError(f"PDF export failed with exit code {process.exitcode}")

        finally:
            # Clean up temp HTML file
            Path(html_path).unlink()

    def _compress_pdf(self, pdf_path: Path) -> None:
        """Compress PDF file using pikepdf."""
        with pikepdf.open(pdf_path) as pdf:
            temp_path = pdf_path.with_suffix('.tmp.pdf')
            pdf.save(
                temp_path,
                compress_streams=True,
                object_stream_mode=pikepdf.ObjectStreamMode.generate,
                linearize=True,
            )
        temp_path.replace(pdf_path)
