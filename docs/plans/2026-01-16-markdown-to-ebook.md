# Markdown to eBook Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** 构建一个本地 GUI 工具，将多篇 Markdown 文件（支持 Obsidian 语法）合并处理成 PDF 或 EPUB 电子书。

**Architecture:** 采用分层架构：GUI 界面层（PyQt6）→ 核心处理层（解析器 + 渲染器）→ 导出层（PDF/EPUB）。Markdown 解析使用 markdown-it-py 并扩展 Obsidian 语法支持，PDF 通过 Playwright 渲染 HTML 生成，EPUB 使用 ebooklib 打包。

**Tech Stack:** PyQt6, markdown-it-py, Playwright, ebooklib, Python 3.11+

---

## Task 1: 项目初始化

**Files:**
- Create: `requirements.txt`
- Create: `src/__init__.py`
- Create: `src/main.py`
- Create: `tests/__init__.py`
- Create: `pyproject.toml`

**Step 1: 创建 requirements.txt**

```txt
PyQt6>=6.5.0
markdown-it-py>=3.0.0
mdit-py-plugins>=0.4.0
playwright>=1.40.0
ebooklib>=0.18
pytest>=7.4.0
pytest-qt>=4.2.0
```

**Step 2: 创建 pyproject.toml**

```toml
[project]
name = "markdown-to-ebook"
version = "0.1.0"
description = "Convert Markdown files to PDF/EPUB ebooks"
requires-python = ">=3.11"

[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]
```

**Step 3: 创建项目目录结构**

```bash
mkdir -p src/gui src/parser src/renderer src/renderer/styles src/exporter tests assets/fonts
touch src/__init__.py src/gui/__init__.py src/parser/__init__.py src/renderer/__init__.py src/exporter/__init__.py tests/__init__.py
```

**Step 4: 创建入口文件 src/main.py**

```python
"""Markdown to eBook - Main entry point."""
import sys


def main():
    """Application entry point."""
    print("Markdown to eBook - Starting...")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

**Step 5: 安装依赖并验证**

Run: `pip install -r requirements.txt`
Run: `python src/main.py`
Expected: "Markdown to eBook - Starting..."

**Step 6: 安装 Playwright 浏览器**

Run: `playwright install chromium`

**Step 7: Commit**

```bash
git init
git add .
git commit -m "chore: initialize project structure and dependencies"
```

---

## Task 2: Markdown 基础解析器

**Files:**
- Create: `src/parser/markdown.py`
- Create: `tests/test_markdown_parser.py`

**Step 1: Write the failing test for basic markdown parsing**

```python
# tests/test_markdown_parser.py
"""Tests for Markdown parser."""
import pytest
from src.parser.markdown import MarkdownParser


class TestMarkdownParser:
    """Test basic markdown parsing."""

    def test_parse_heading(self):
        """Test parsing headings."""
        parser = MarkdownParser()
        result = parser.parse("# Hello World")
        assert "<h1>" in result
        assert "Hello World" in result

    def test_parse_paragraph(self):
        """Test parsing paragraphs."""
        parser = MarkdownParser()
        result = parser.parse("This is a paragraph.")
        assert "<p>" in result
        assert "This is a paragraph." in result

    def test_parse_code_block(self):
        """Test parsing code blocks."""
        parser = MarkdownParser()
        md = "```python\nprint('hello')\n```"
        result = parser.parse(md)
        assert "<pre>" in result or "<code>" in result
        assert "print" in result

    def test_parse_list(self):
        """Test parsing lists."""
        parser = MarkdownParser()
        md = "- item 1\n- item 2"
        result = parser.parse(md)
        assert "<ul>" in result
        assert "<li>" in result
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_markdown_parser.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Write minimal implementation**

```python
# src/parser/markdown.py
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
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_markdown_parser.py -v`
Expected: All 4 tests PASS

**Step 5: Commit**

```bash
git add src/parser/markdown.py tests/test_markdown_parser.py
git commit -m "feat: add basic Markdown parser with markdown-it-py"
```

---

## Task 3: Obsidian 语法扩展 - Highlight 和 Wikilinks

**Files:**
- Modify: `src/parser/markdown.py`
- Create: `src/parser/obsidian.py`
- Create: `tests/test_obsidian_parser.py`

**Step 1: Write failing tests for highlight syntax**

```python
# tests/test_obsidian_parser.py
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
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_obsidian_parser.py -v`
Expected: FAIL with "ModuleNotFoundError"

**Step 3: Write ObsidianParser implementation**

```python
# src/parser/obsidian.py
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
```

**Step 4: Run test to verify it passes**

Run: `pytest tests/test_obsidian_parser.py -v`
Expected: All 4 tests PASS

**Step 5: Commit**

```bash
git add src/parser/obsidian.py tests/test_obsidian_parser.py
git commit -m "feat: add Obsidian highlight and wikilink syntax support"
```

---

## Task 4: Obsidian Callouts 支持

**Files:**
- Modify: `src/parser/obsidian.py`
- Modify: `tests/test_obsidian_parser.py`

**Step 1: Write failing tests for callouts**

```python
# Add to tests/test_obsidian_parser.py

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
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_obsidian_parser.py::TestCallouts -v`
Expected: FAIL

**Step 3: Add callout processing to ObsidianParser**

```python
# Add to src/parser/obsidian.py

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
```

**Step 4: Update parse method to include callouts**

```python
# Update parse method in src/parser/obsidian.py

    def parse(self, text: str) -> str:
        """Parse Obsidian markdown to HTML."""
        text = self._process_callouts(text)
        text = self._process_highlights(text)
        text = self._process_wikilinks(text)
        return self.md.render(text)
```

**Step 5: Run test to verify it passes**

Run: `pytest tests/test_obsidian_parser.py -v`
Expected: All tests PASS

**Step 6: Commit**

```bash
git add src/parser/obsidian.py tests/test_obsidian_parser.py
git commit -m "feat: add Obsidian callout syntax support"
```

---

## Task 5: Frontmatter 解析

**Files:**
- Modify: `src/parser/obsidian.py`
- Modify: `tests/test_obsidian_parser.py`

**Step 1: Write failing tests for frontmatter**

```python
# Add to tests/test_obsidian_parser.py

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
        assert "# Content here" in content

    def test_no_frontmatter(self):
        """Test document without frontmatter."""
        parser = ObsidianParser()
        md = "# Just content"
        metadata, content = parser.parse_with_metadata(md)
        assert metadata == {}
        assert "# Just content" in content
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_obsidian_parser.py::TestFrontmatter -v`
Expected: FAIL

**Step 3: Add frontmatter parsing**

```python
# Add to src/parser/obsidian.py
import yaml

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
```

**Step 4: Add yaml to requirements.txt**

```txt
# Add to requirements.txt
PyYAML>=6.0
```

**Step 5: Install and run tests**

Run: `pip install PyYAML`
Run: `pytest tests/test_obsidian_parser.py::TestFrontmatter -v`
Expected: All tests PASS

**Step 6: Commit**

```bash
git add src/parser/obsidian.py tests/test_obsidian_parser.py requirements.txt
git commit -m "feat: add YAML frontmatter parsing support"
```

---

## Task 6: HTML 渲染器与 Flexoki 样式

**Files:**
- Create: `src/renderer/html.py`
- Create: `src/renderer/styles/flexoki.css`
- Create: `tests/test_html_renderer.py`

**Step 1: Write failing tests for HTML renderer**

```python
# tests/test_html_renderer.py
"""Tests for HTML renderer."""
import pytest
from src.renderer.html import HTMLRenderer


class TestHTMLRenderer:
    """Test HTML document generation."""

    def test_render_basic_document(self):
        """Test rendering a basic HTML document."""
        renderer = HTMLRenderer()
        html = renderer.render(
            content="<p>Hello World</p>",
            title="Test Book"
        )
        assert "<!DOCTYPE html>" in html
        assert "<title>Test Book</title>" in html
        assert "<p>Hello World</p>" in html

    def test_render_with_toc(self):
        """Test rendering with table of contents."""
        renderer = HTMLRenderer()
        chapters = [
            {"title": "Chapter 1", "anchor": "ch1"},
            {"title": "Chapter 2", "anchor": "ch2"},
        ]
        html = renderer.render(
            content="<h1 id='ch1'>Chapter 1</h1>",
            title="Book",
            toc=chapters
        )
        assert "Chapter 1" in html
        assert 'href="#ch1"' in html

    def test_flexoki_styles_included(self):
        """Test that Flexoki styles are included."""
        renderer = HTMLRenderer()
        html = renderer.render(content="<p>Test</p>", title="Test")
        assert "--bg-primary" in html or "FFFCF0" in html
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_html_renderer.py -v`
Expected: FAIL

**Step 3: Create Flexoki CSS**

```css
/* src/renderer/styles/flexoki.css */
:root {
  --bg-primary: #FFFCF0;
  --bg-secondary: #F2F0E5;
  --text-primary: #100F0F;
  --text-secondary: #6F6E69;
  --text-link: #205EA6;
  --highlight: #F0DFA0;
  --border: #E6E4D9;

  /* Callout colors */
  --callout-note: #205EA6;
  --callout-tip: #66800B;
  --callout-warning: #AD5700;
  --callout-danger: #AF3029;
  --callout-info: #24837B;
}

* {
  box-sizing: border-box;
}

body {
  font-family: "XiQue Songti", "Noto Serif SC", serif;
  font-size: 14pt;
  line-height: 1.7;
  color: var(--text-primary);
  background-color: var(--bg-primary);
  margin: 0;
  padding: 0.5in 0.6in;
}

h1, h2, h3, h4, h5, h6 {
  font-weight: bold;
  margin-top: 1.5em;
  margin-bottom: 0.5em;
  line-height: 1.3;
}

h1 { font-size: 1.8em; }
h2 { font-size: 1.5em; }
h3 { font-size: 1.25em; }
h4 { font-size: 1.1em; }

p {
  margin: 0.8em 0;
  text-align: justify;
}

a {
  color: var(--text-link);
  text-decoration: none;
}

a:hover {
  text-decoration: underline;
}

code {
  font-family: "JetBrains Mono", "Consolas", monospace;
  font-size: 0.85em;
  background-color: var(--bg-secondary);
  padding: 0.1em 0.3em;
  border-radius: 3px;
}

pre {
  background-color: var(--bg-secondary);
  padding: 1em;
  border-radius: 5px;
  overflow-x: auto;
  font-size: 12pt;
}

pre code {
  background: none;
  padding: 0;
}

blockquote {
  border-left: 3px solid var(--border);
  margin: 1em 0;
  padding-left: 1em;
  color: var(--text-secondary);
}

mark {
  background-color: var(--highlight);
  color: var(--text-primary);
  padding: 0.1em 0.2em;
  border-radius: 2px;
}

/* Callouts */
.callout {
  margin: 1em 0;
  padding: 1em;
  border-radius: 5px;
  border-left: 4px solid;
}

.callout-title {
  font-weight: bold;
  margin-bottom: 0.5em;
}

.callout-note {
  background-color: rgba(32, 94, 166, 0.1);
  border-color: var(--callout-note);
}

.callout-tip {
  background-color: rgba(102, 128, 11, 0.1);
  border-color: var(--callout-tip);
}

.callout-warning {
  background-color: rgba(173, 87, 0, 0.1);
  border-color: var(--callout-warning);
}

.callout-danger {
  background-color: rgba(175, 48, 41, 0.1);
  border-color: var(--callout-danger);
}

.callout-info {
  background-color: rgba(36, 131, 123, 0.1);
  border-color: var(--callout-info);
}

/* Table of Contents */
.toc {
  margin: 2em 0;
  padding: 1em;
}

.toc h2 {
  text-align: center;
  margin-bottom: 1em;
}

.toc ul {
  list-style: none;
  padding: 0;
}

.toc li {
  margin: 0.5em 0;
}

.toc a {
  display: flex;
  justify-content: space-between;
}

.toc .page-num {
  color: var(--text-secondary);
}

/* Tables */
table {
  border-collapse: collapse;
  width: 100%;
  margin: 1em 0;
}

th, td {
  border: 1px solid var(--border);
  padding: 0.5em;
  text-align: left;
}

th {
  background-color: var(--bg-secondary);
}

/* Page breaks for PDF */
.page-break {
  page-break-after: always;
}

@media print {
  body {
    padding: 0;
  }

  .page-break {
    page-break-after: always;
  }
}
```

**Step 4: Create HTML renderer**

```python
# src/renderer/html.py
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

        items = []
        for entry in toc:
            title = entry.get("title", "")
            anchor = entry.get("anchor", "")
            page = entry.get("page", "")
            indent = entry.get("level", 0) * 20

            items.append(
                f'<li style="margin-left: {indent}px;">'
                f'<a href="#{anchor}">'
                f'<span>{title}</span>'
                f'<span class="page-num">{page}</span>'
                f'</a></li>'
            )

        return f"""<nav class="toc">
<h2>目 录</h2>
<ul>
{''.join(items)}
</ul>
</nav>
<div class="page-break"></div>"""
```

**Step 5: Run tests**

Run: `pytest tests/test_html_renderer.py -v`
Expected: All tests PASS

**Step 6: Commit**

```bash
git add src/renderer/html.py src/renderer/styles/flexoki.css tests/test_html_renderer.py
git commit -m "feat: add HTML renderer with Flexoki styling"
```

---

## Task 7: PDF 导出器

**Files:**
- Create: `src/exporter/pdf.py`
- Create: `tests/test_pdf_exporter.py`

**Step 1: Write failing tests for PDF exporter**

```python
# tests/test_pdf_exporter.py
"""Tests for PDF exporter."""
import pytest
from pathlib import Path
from src.exporter.pdf import PDFExporter


class TestPDFExporter:
    """Test PDF generation."""

    @pytest.fixture
    def exporter(self):
        """Create PDF exporter instance."""
        return PDFExporter()

    @pytest.fixture
    def sample_html(self):
        """Sample HTML for testing."""
        return """<!DOCTYPE html>
<html><head><title>Test</title></head>
<body><h1>Hello World</h1><p>Test content</p></body>
</html>"""

    def test_export_creates_file(self, exporter, sample_html, tmp_path):
        """Test that export creates a PDF file."""
        output_path = tmp_path / "test.pdf"
        exporter.export(sample_html, output_path)
        assert output_path.exists()
        assert output_path.stat().st_size > 0

    def test_export_with_custom_size(self, exporter, sample_html, tmp_path):
        """Test export with custom page size."""
        output_path = tmp_path / "custom.pdf"
        exporter.export(
            sample_html,
            output_path,
            width="6in",
            height="8.5in"
        )
        assert output_path.exists()
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_pdf_exporter.py -v`
Expected: FAIL

**Step 3: Write PDF exporter implementation**

```python
# src/exporter/pdf.py
"""PDF exporter using Playwright."""
import asyncio
from pathlib import Path
from playwright.async_api import async_playwright


class PDFExporter:
    """Export HTML to PDF using Playwright."""

    def __init__(self):
        """Initialize PDF exporter."""
        self.default_width = "6in"
        self.default_height = "8.5in"
        self.default_margin = {
            "top": "0.5in",
            "bottom": "0.5in",
            "left": "0.6in",
            "right": "0.6in",
        }

    def export(
        self,
        html: str,
        output_path: Path | str,
        width: str | None = None,
        height: str | None = None,
    ) -> None:
        """Export HTML to PDF.

        Args:
            html: HTML content to convert.
            output_path: Path for output PDF file.
            width: Page width (default: 6in).
            height: Page height (default: 8.5in).
        """
        asyncio.run(self._export_async(
            html,
            Path(output_path),
            width or self.default_width,
            height or self.default_height,
        ))

    async def _export_async(
        self,
        html: str,
        output_path: Path,
        width: str,
        height: str,
    ) -> None:
        """Async implementation of PDF export."""
        async with async_playwright() as p:
            browser = await p.chromium.launch()
            page = await browser.new_page()

            await page.set_content(html, wait_until="networkidle")

            await page.pdf(
                path=str(output_path),
                width=width,
                height=height,
                margin=self.default_margin,
                print_background=True,
                display_header_footer=True,
                footer_template="""
                    <div style="font-size: 10pt; text-align: center; width: 100%;">
                        <span class="pageNumber"></span>
                    </div>
                """,
                header_template="<div></div>",
            )

            await browser.close()
```

**Step 4: Run tests**

Run: `pytest tests/test_pdf_exporter.py -v`
Expected: All tests PASS

**Step 5: Commit**

```bash
git add src/exporter/pdf.py tests/test_pdf_exporter.py
git commit -m "feat: add PDF exporter using Playwright"
```

---

## Task 8: EPUB 导出器

**Files:**
- Create: `src/exporter/epub.py`
- Create: `tests/test_epub_exporter.py`

**Step 1: Write failing tests for EPUB exporter**

```python
# tests/test_epub_exporter.py
"""Tests for EPUB exporter."""
import pytest
from pathlib import Path
import zipfile
from src.exporter.epub import EPUBExporter


class TestEPUBExporter:
    """Test EPUB generation."""

    @pytest.fixture
    def exporter(self):
        """Create EPUB exporter instance."""
        return EPUBExporter()

    def test_export_creates_file(self, exporter, tmp_path):
        """Test that export creates an EPUB file."""
        chapters = [
            {"title": "Chapter 1", "content": "<p>Content 1</p>"},
            {"title": "Chapter 2", "content": "<p>Content 2</p>"},
        ]
        output_path = tmp_path / "test.epub"

        exporter.export(
            chapters=chapters,
            output_path=output_path,
            title="Test Book",
            author="Test Author",
        )

        assert output_path.exists()
        # Verify it's a valid EPUB (zip file)
        assert zipfile.is_zipfile(output_path)

    def test_export_contains_chapters(self, exporter, tmp_path):
        """Test that EPUB contains chapter content."""
        chapters = [
            {"title": "Introduction", "content": "<p>Welcome</p>"},
        ]
        output_path = tmp_path / "book.epub"

        exporter.export(
            chapters=chapters,
            output_path=output_path,
            title="My Book",
        )

        # Check EPUB contents
        with zipfile.ZipFile(output_path) as zf:
            names = zf.namelist()
            # Should contain EPUB structure
            assert any("content" in n.lower() or "xhtml" in n.lower() for n in names)
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_epub_exporter.py -v`
Expected: FAIL

**Step 3: Write EPUB exporter implementation**

```python
# src/exporter/epub.py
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
```

**Step 4: Run tests**

Run: `pytest tests/test_epub_exporter.py -v`
Expected: All tests PASS

**Step 5: Commit**

```bash
git add src/exporter/epub.py tests/test_epub_exporter.py
git commit -m "feat: add EPUB exporter using ebooklib"
```

---

## Task 9: 文档处理器（整合解析和导出）

**Files:**
- Create: `src/processor.py`
- Create: `tests/test_processor.py`

**Step 1: Write failing tests for document processor**

```python
# tests/test_processor.py
"""Tests for document processor."""
import pytest
from pathlib import Path
from src.processor import DocumentProcessor


class TestDocumentProcessor:
    """Test document processing pipeline."""

    @pytest.fixture
    def processor(self):
        """Create processor instance."""
        return DocumentProcessor()

    @pytest.fixture
    def sample_md_files(self, tmp_path):
        """Create sample markdown files."""
        (tmp_path / "01-intro.md").write_text(
            "---\ntitle: Introduction\n---\n# Introduction\nWelcome!",
            encoding="utf-8"
        )
        (tmp_path / "02-chapter.md").write_text(
            "# Chapter 1\nContent here with ==highlight==.",
            encoding="utf-8"
        )
        return [
            tmp_path / "01-intro.md",
            tmp_path / "02-chapter.md",
        ]

    def test_process_files_to_html(self, processor, sample_md_files):
        """Test processing files to HTML."""
        result = processor.process_files(sample_md_files)
        assert "Introduction" in result["html"]
        assert "Chapter 1" in result["html"]
        assert "<mark>" in result["html"]

    def test_process_extracts_toc(self, processor, sample_md_files):
        """Test TOC extraction."""
        result = processor.process_files(sample_md_files)
        toc = result["toc"]
        assert len(toc) >= 2
        assert any("Introduction" in entry["title"] for entry in toc)

    def test_export_to_pdf(self, processor, sample_md_files, tmp_path):
        """Test exporting to PDF."""
        output = tmp_path / "output.pdf"
        processor.export_pdf(sample_md_files, output, title="Test Book")
        assert output.exists()

    def test_export_to_epub(self, processor, sample_md_files, tmp_path):
        """Test exporting to EPUB."""
        output = tmp_path / "output.epub"
        processor.export_epub(sample_md_files, output, title="Test Book")
        assert output.exists()
```

**Step 2: Run test to verify it fails**

Run: `pytest tests/test_processor.py -v`
Expected: FAIL

**Step 3: Write document processor**

```python
# src/processor.py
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
            Dict with 'html', 'toc', and 'chapters'.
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
            chapters.append({
                "title": chapter_title,
                "content": html,
                "html": chapter_html,
            })

            # Add to TOC
            toc.append({
                "title": chapter_title,
                "anchor": anchor,
                "level": 0,
            })

            # Extract sub-headings for TOC
            for match in re.finditer(r'<h([2-3])[^>]*>([^<]+)</h\1>', html):
                level = int(match.group(1)) - 1
                heading = match.group(2).strip()
                sub_anchor = self._make_anchor(heading)
                toc.append({
                    "title": heading,
                    "anchor": sub_anchor,
                    "level": level,
                })

        # Combine all chapters
        combined_html = "\n".join(c["html"] for c in chapters)
        full_html = self.renderer.render(
            content=combined_html,
            title=title,
            author=author,
            toc=toc,
        )

        return {
            "html": full_html,
            "toc": toc,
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
```

**Step 4: Run tests**

Run: `pytest tests/test_processor.py -v`
Expected: All tests PASS

**Step 5: Commit**

```bash
git add src/processor.py tests/test_processor.py
git commit -m "feat: add document processor for pipeline orchestration"
```

---

## Task 10: GUI 主窗口框架

**Files:**
- Create: `src/gui/main_window.py`
- Modify: `src/main.py`

**Step 1: Create basic main window**

```python
# src/gui/main_window.py
"""Main window for Markdown to eBook."""
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QCheckBox, QLineEdit,
    QGroupBox, QFormLayout, QComboBox, QFileDialog,
    QMessageBox,
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QDragEnterEvent, QDropEvent
from pathlib import Path


class MainWindow(QMainWindow):
    """Main application window."""

    def __init__(self):
        """Initialize main window."""
        super().__init__()
        self.setWindowTitle("Markdown to eBook")
        self.setMinimumSize(800, 600)

        self.files: list[Path] = []

        self._setup_ui()

    def _setup_ui(self):
        """Set up the user interface."""
        central = QWidget()
        self.setCentralWidget(central)

        layout = QHBoxLayout(central)

        # Left panel - drop zone and file list
        left_panel = QVBoxLayout()

        # Drop zone
        self.drop_zone = DropZone()
        self.drop_zone.files_dropped.connect(self._on_files_dropped)
        left_panel.addWidget(self.drop_zone)

        # File list placeholder
        self.file_list_label = QLabel("文件列表（可拖拽排序）")
        left_panel.addWidget(self.file_list_label)

        layout.addLayout(left_panel, stretch=2)

        # Right panel - settings
        right_panel = QVBoxLayout()

        settings_group = QGroupBox("设置")
        settings_layout = QFormLayout()

        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("书名")
        settings_layout.addRow("书名:", self.title_input)

        self.author_input = QLineEdit()
        self.author_input.setPlaceholderText("作者")
        settings_layout.addRow("作者:", self.author_input)

        self.font_combo = QComboBox()
        self.font_combo.addItems(["喜鹊宋体简繁", "思源宋体", "系统默认"])
        settings_layout.addRow("字体:", self.font_combo)

        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Flexoki", "Catppuccin", "Nord"])
        settings_layout.addRow("主题:", self.theme_combo)

        settings_group.setLayout(settings_layout)
        right_panel.addWidget(settings_group)

        # Output format
        format_group = QGroupBox("输出格式")
        format_layout = QHBoxLayout()
        self.pdf_check = QCheckBox("PDF")
        self.pdf_check.setChecked(True)
        self.epub_check = QCheckBox("EPUB")
        self.epub_check.setChecked(True)
        format_layout.addWidget(self.pdf_check)
        format_layout.addWidget(self.epub_check)
        format_group.setLayout(format_layout)
        right_panel.addWidget(format_group)

        right_panel.addStretch()

        # Buttons
        btn_layout = QHBoxLayout()
        self.preview_btn = QPushButton("预览")
        self.preview_btn.clicked.connect(self._on_preview)
        self.generate_btn = QPushButton("生成")
        self.generate_btn.clicked.connect(self._on_generate)
        btn_layout.addWidget(self.preview_btn)
        btn_layout.addWidget(self.generate_btn)
        right_panel.addLayout(btn_layout)

        layout.addLayout(right_panel, stretch=1)

    def _on_files_dropped(self, paths: list[Path]):
        """Handle dropped files."""
        self.files.extend(paths)
        self._update_file_list()

    def _update_file_list(self):
        """Update file list display."""
        text = "文件列表:\n" + "\n".join(f"  - {p.name}" for p in self.files)
        self.file_list_label.setText(text)

    def _on_preview(self):
        """Handle preview button click."""
        if not self.files:
            QMessageBox.warning(self, "警告", "请先添加文件")
            return
        # TODO: Implement preview
        QMessageBox.information(self, "预览", "预览功能开发中...")

    def _on_generate(self):
        """Handle generate button click."""
        if not self.files:
            QMessageBox.warning(self, "警告", "请先添加文件")
            return

        output_dir = QFileDialog.getExistingDirectory(self, "选择输出目录")
        if not output_dir:
            return

        # TODO: Implement generation
        QMessageBox.information(self, "生成", f"将生成到: {output_dir}")


class DropZone(QLabel):
    """Drag and drop zone for files."""

    from PyQt6.QtCore import pyqtSignal
    files_dropped = pyqtSignal(list)

    def __init__(self):
        """Initialize drop zone."""
        super().__init__()
        self.setText("将文件或文件夹\n拖放到此处\n\n或点击选择文件")
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setStyleSheet("""
            QLabel {
                border: 2px dashed #ccc;
                border-radius: 10px;
                padding: 40px;
                background: #f9f9f9;
                min-height: 150px;
            }
            QLabel:hover {
                border-color: #999;
                background: #f0f0f0;
            }
        """)
        self.setAcceptDrops(True)

    def dragEnterEvent(self, event: QDragEnterEvent):
        """Handle drag enter."""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            self.setStyleSheet(self.styleSheet().replace("#ccc", "#205EA6"))

    def dragLeaveEvent(self, event):
        """Handle drag leave."""
        self.setStyleSheet(self.styleSheet().replace("#205EA6", "#ccc"))

    def dropEvent(self, event: QDropEvent):
        """Handle file drop."""
        self.setStyleSheet(self.styleSheet().replace("#205EA6", "#ccc"))

        paths = []
        for url in event.mimeData().urls():
            path = Path(url.toLocalFile())
            if path.is_file() and path.suffix == ".md":
                paths.append(path)
            elif path.is_dir():
                paths.extend(path.rglob("*.md"))

        if paths:
            self.files_dropped.emit(sorted(paths))

    def mousePressEvent(self, event):
        """Handle click to select files."""
        from PyQt6.QtWidgets import QFileDialog
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "选择 Markdown 文件",
            "",
            "Markdown Files (*.md);;All Files (*)"
        )
        if files:
            self.files_dropped.emit([Path(f) for f in files])
```

**Step 2: Update main.py to launch GUI**

```python
# src/main.py
"""Markdown to eBook - Main entry point."""
import sys
from PyQt6.QtWidgets import QApplication
from src.gui.main_window import MainWindow


def main():
    """Application entry point."""
    app = QApplication(sys.argv)
    app.setApplicationName("Markdown to eBook")

    window = MainWindow()
    window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
```

**Step 3: Run and verify GUI launches**

Run: `python src/main.py`
Expected: GUI window opens with drop zone and settings panel

**Step 4: Commit**

```bash
git add src/gui/main_window.py src/main.py
git commit -m "feat: add basic GUI framework with PyQt6"
```

---

## Task 11: 可拖拽排序的文件列表

**Files:**
- Create: `src/gui/file_list.py`
- Modify: `src/gui/main_window.py`

**Step 1: Create draggable file list widget**

```python
# src/gui/file_list.py
"""Draggable file list widget."""
from PyQt6.QtWidgets import (
    QListWidget, QListWidgetItem, QAbstractItemView,
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QIcon
from pathlib import Path


class FileListWidget(QListWidget):
    """List widget with drag-and-drop reordering."""

    files_changed = pyqtSignal(list)

    def __init__(self):
        """Initialize file list."""
        super().__init__()
        self.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)
        self.setDefaultDropAction(Qt.DropAction.MoveAction)
        self.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)

        self.setStyleSheet("""
            QListWidget {
                border: 1px solid #ddd;
                border-radius: 5px;
                padding: 5px;
            }
            QListWidget::item {
                padding: 8px;
                border-bottom: 1px solid #eee;
            }
            QListWidget::item:selected {
                background: #e8f0fe;
                color: #1a73e8;
            }
        """)

        self.model().rowsMoved.connect(self._on_rows_moved)

    def add_files(self, paths: list[Path]):
        """Add files to the list.

        Args:
            paths: List of file paths to add.
        """
        for path in paths:
            if not self._has_file(path):
                item = FileListItem(path)
                self.addItem(item)

        self._emit_files_changed()

    def remove_selected(self):
        """Remove selected items."""
        for item in self.selectedItems():
            self.takeItem(self.row(item))
        self._emit_files_changed()

    def get_files(self) -> list[Path]:
        """Get ordered list of files.

        Returns:
            List of file paths in current order.
        """
        return [
            self.item(i).path
            for i in range(self.count())
        ]

    def clear_files(self):
        """Clear all files."""
        self.clear()
        self._emit_files_changed()

    def _has_file(self, path: Path) -> bool:
        """Check if file is already in list."""
        for i in range(self.count()):
            if self.item(i).path == path:
                return True
        return False

    def _on_rows_moved(self):
        """Handle row reordering."""
        self._emit_files_changed()

    def _emit_files_changed(self):
        """Emit signal with current file list."""
        self.files_changed.emit(self.get_files())


class FileListItem(QListWidgetItem):
    """List item representing a file."""

    def __init__(self, path: Path):
        """Initialize file item.

        Args:
            path: Path to the file.
        """
        super().__init__()
        self.path = path
        self.setText(f"≡  {path.name}")
        self.setToolTip(str(path))
```

**Step 2: Update main window to use file list**

Add to `main_window.py` imports and replace file list label:

```python
# In _setup_ui(), replace file_list_label with:
from src.gui.file_list import FileListWidget

# In left_panel setup:
self.file_list = FileListWidget()
self.file_list.files_changed.connect(self._on_files_changed)
left_panel.addWidget(self.file_list, stretch=1)

# Remove selected button
remove_btn = QPushButton("移除选中")
remove_btn.clicked.connect(self.file_list.remove_selected)
left_panel.addWidget(remove_btn)

# Update _on_files_dropped:
def _on_files_dropped(self, paths: list[Path]):
    self.file_list.add_files(paths)

def _on_files_changed(self, files: list[Path]):
    self.files = files
```

**Step 3: Test drag and drop reordering**

Run: `python src/main.py`
Expected: Files can be reordered by dragging

**Step 4: Commit**

```bash
git add src/gui/file_list.py src/gui/main_window.py
git commit -m "feat: add draggable file list with reordering support"
```

---

## Task 12: 集成生成功能

**Files:**
- Modify: `src/gui/main_window.py`

**Step 1: Integrate processor with GUI**

```python
# Update _on_generate in main_window.py

from src.processor import DocumentProcessor

def _on_generate(self):
    """Handle generate button click."""
    files = self.file_list.get_files()
    if not files:
        QMessageBox.warning(self, "警告", "请先添加文件")
        return

    if not self.pdf_check.isChecked() and not self.epub_check.isChecked():
        QMessageBox.warning(self, "警告", "请至少选择一种输出格式")
        return

    output_dir = QFileDialog.getExistingDirectory(self, "选择输出目录")
    if not output_dir:
        return

    output_path = Path(output_dir)
    title = self.title_input.text() or "Untitled"
    author = self.author_input.text()

    try:
        processor = DocumentProcessor()

        if self.pdf_check.isChecked():
            pdf_path = output_path / f"{title}.pdf"
            processor.export_pdf(files, pdf_path, title, author)

        if self.epub_check.isChecked():
            epub_path = output_path / f"{title}.epub"
            processor.export_epub(files, epub_path, title, author)

        QMessageBox.information(
            self,
            "完成",
            f"电子书已生成到:\n{output_dir}"
        )
    except Exception as e:
        QMessageBox.critical(self, "错误", f"生成失败:\n{str(e)}")
```

**Step 2: Add progress indicator**

```python
# Add to main_window.py

from PyQt6.QtWidgets import QProgressDialog
from PyQt6.QtCore import QThread, pyqtSignal

class GenerateWorker(QThread):
    """Background worker for ebook generation."""

    finished = pyqtSignal(str)
    error = pyqtSignal(str)
    progress = pyqtSignal(str)

    def __init__(self, files, output_dir, title, author, pdf, epub):
        super().__init__()
        self.files = files
        self.output_dir = output_dir
        self.title = title
        self.author = author
        self.pdf = pdf
        self.epub = epub

    def run(self):
        try:
            from src.processor import DocumentProcessor
            processor = DocumentProcessor()
            output_path = Path(self.output_dir)

            if self.pdf:
                self.progress.emit("正在生成 PDF...")
                pdf_path = output_path / f"{self.title}.pdf"
                processor.export_pdf(self.files, pdf_path, self.title, self.author)

            if self.epub:
                self.progress.emit("正在生成 EPUB...")
                epub_path = output_path / f"{self.title}.epub"
                processor.export_epub(self.files, epub_path, self.title, self.author)

            self.finished.emit(self.output_dir)
        except Exception as e:
            self.error.emit(str(e))
```

**Step 3: Test full generation flow**

Run: `python src/main.py`
- Add markdown files
- Fill in title/author
- Click generate
Expected: PDF and EPUB files created

**Step 4: Commit**

```bash
git add src/gui/main_window.py
git commit -m "feat: integrate document processor with GUI"
```

---

## Task 13: 最终测试与打磨

**Files:**
- Run all tests
- Create sample test files

**Step 1: Run full test suite**

Run: `pytest tests/ -v --tb=short`
Expected: All tests PASS

**Step 2: Create sample markdown for testing**

```markdown
<!-- tests/fixtures/sample.md -->
---
title: 示例文档
author: 测试作者
---

# 第一章 介绍

这是一个示例文档，用于测试 Markdown to eBook 工具。

## 1.1 功能特点

- 支持 **粗体** 和 *斜体*
- 支持 ==高亮文本==
- 支持 [[Wikilinks]] 链接

## 1.2 代码示例

```python
def hello():
    print("Hello, World!")
```

> [!note] 注意
> 这是一个 Callout 提示框

> [!tip] 技巧
> 这里是一些有用的技巧

## 1.3 表格

| 功能 | 支持 |
|------|------|
| PDF | ✅ |
| EPUB | ✅ |
```

**Step 3: Manual integration test**

Run: `python src/main.py`
- Add `tests/fixtures/sample.md`
- Set title: "测试电子书"
- Generate PDF and EPUB
Expected: Both files generated correctly with proper formatting

**Step 4: Final commit**

```bash
git add .
git commit -m "test: add integration tests and sample fixtures"
```

---

## Summary

完成以上 13 个 Task 后，项目将具备：

1. ✅ 完整的 Markdown 解析（包括 Obsidian 语法）
2. ✅ HTML 渲染与 Flexoki 样式
3. ✅ PDF 导出（通过 Playwright）
4. ✅ EPUB 导出（通过 ebooklib）
5. ✅ PyQt6 GUI 界面
6. ✅ 文件拖放与排序功能
7. ✅ 完整的测试覆盖

后续可扩展：
- 预览功能
- 更多主题支持
- 自定义 CSS
- 封面图片设置
