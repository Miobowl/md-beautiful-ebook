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
