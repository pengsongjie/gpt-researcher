"""Unit tests for gpt_researcher.scraper.utils module."""

import pytest
from bs4 import BeautifulSoup

from gpt_researcher.scraper.utils import (
    clean_soup,
    extract_title,
    get_image_hash,
    get_relevant_images,
    get_text_from_soup,
    parse_dimension,
)


class TestParseDimension:
    def test_integer_string(self):
        assert parse_dimension("800") == 800

    def test_px_suffix(self):
        assert parse_dimension("600px") == 600

    def test_PX_uppercase(self):
        assert parse_dimension("400PX") == 400

    def test_float_value(self):
        assert parse_dimension("409.12") == 409

    def test_float_with_px(self):
        assert parse_dimension("123.45px") == 123

    def test_invalid_value(self):
        assert parse_dimension("abc") is None

    def test_empty_string(self):
        assert parse_dimension("") is None


class TestExtractTitle:
    def test_with_title(self):
        soup = BeautifulSoup("<html><head><title>Test Page</title></head></html>", "html.parser")
        assert extract_title(soup) == "Test Page"

    def test_without_title(self):
        soup = BeautifulSoup("<html><head></head></html>", "html.parser")
        assert extract_title(soup) == ""

    def test_empty_title(self):
        soup = BeautifulSoup("<html><head><title></title></head></html>", "html.parser")
        assert extract_title(soup) is None


class TestGetImageHash:
    def test_basic_url(self):
        url = "https://example.com/images/photo.jpg"
        h = get_image_hash(url)
        assert h is not None
        assert isinstance(h, str)
        assert len(h) == 32  # MD5 hex digest length

    def test_same_url_same_hash(self):
        url = "https://example.com/images/photo.jpg"
        assert get_image_hash(url) == get_image_hash(url)

    def test_different_urls_different_hash(self):
        url1 = "https://example.com/images/photo1.jpg"
        url2 = "https://example.com/images/photo2.jpg"
        assert get_image_hash(url1) != get_image_hash(url2)

    def test_url_with_query_params(self):
        url = "https://cdn.example.com/img?url=https://source.com/photo.jpg&w=800"
        h = get_image_hash(url)
        assert h is not None

    def test_cdn_url_parameter(self):
        url1 = "https://cdn.example.com/img?url=https://source.com/a.jpg"
        url2 = "https://cdn.example.com/img?url=https://source.com/b.jpg"
        assert get_image_hash(url1) != get_image_hash(url2)


class TestCleanSoup:
    def test_removes_script_tags(self):
        html = "<html><body><script>alert('hi')</script><p>Content</p></body></html>"
        soup = BeautifulSoup(html, "html.parser")
        cleaned = clean_soup(soup)
        assert cleaned.find("script") is None
        assert cleaned.find("p") is not None

    def test_removes_style_tags(self):
        html = "<html><body><style>.x{color:red}</style><p>Content</p></body></html>"
        soup = BeautifulSoup(html, "html.parser")
        cleaned = clean_soup(soup)
        assert cleaned.find("style") is None

    def test_removes_nav_tags(self):
        html = "<html><body><nav>Navigation</nav><p>Content</p></body></html>"
        soup = BeautifulSoup(html, "html.parser")
        cleaned = clean_soup(soup)
        assert cleaned.find("nav") is None

    def test_removes_footer_tags(self):
        html = "<html><body><footer>Footer</footer><p>Content</p></body></html>"
        soup = BeautifulSoup(html, "html.parser")
        cleaned = clean_soup(soup)
        assert cleaned.find("footer") is None

    def test_removes_header_tags(self):
        html = "<html><body><header>Header</header><p>Content</p></body></html>"
        soup = BeautifulSoup(html, "html.parser")
        cleaned = clean_soup(soup)
        assert cleaned.find("header") is None

    def test_removes_svg_tags(self):
        html = "<html><body><svg></svg><p>Content</p></body></html>"
        soup = BeautifulSoup(html, "html.parser")
        cleaned = clean_soup(soup)
        assert cleaned.find("svg") is None

    def test_removes_elements_with_nav_class(self):
        html = '<html><body><div class="nav">Nav div</div><p>Content</p></body></html>'
        soup = BeautifulSoup(html, "html.parser")
        cleaned = clean_soup(soup)
        assert "Nav div" not in cleaned.get_text()

    def test_removes_elements_with_sidebar_class(self):
        html = '<html><body><div class="sidebar">Sidebar</div><p>Content</p></body></html>'
        soup = BeautifulSoup(html, "html.parser")
        cleaned = clean_soup(soup)
        assert "Sidebar" not in cleaned.get_text()

    def test_preserves_content(self):
        html = "<html><body><p>Important content</p></body></html>"
        soup = BeautifulSoup(html, "html.parser")
        cleaned = clean_soup(soup)
        assert "Important content" in cleaned.get_text()


class TestGetTextFromSoup:
    def test_extracts_text(self):
        html = "<html><body><p>Hello</p><p>World</p></body></html>"
        soup = BeautifulSoup(html, "html.parser")
        text = get_text_from_soup(soup)
        assert "Hello" in text
        assert "World" in text

    def test_removes_excess_whitespace(self):
        html = "<html><body><p>Hello    World</p></body></html>"
        soup = BeautifulSoup(html, "html.parser")
        text = get_text_from_soup(soup)
        assert "Hello World" in text
        assert "    " not in text


class TestGetRelevantImages:
    def test_basic_images(self):
        html = '<html><body><img src="https://example.com/img.jpg" /></body></html>'
        soup = BeautifulSoup(html, "html.parser")
        images = get_relevant_images(soup, "https://example.com")
        assert len(images) == 1
        assert images[0]["url"] == "https://example.com/img.jpg"

    def test_relative_src_resolved(self):
        html = '<html><body><img src="/images/photo.jpg" /></body></html>'
        soup = BeautifulSoup(html, "html.parser")
        images = get_relevant_images(soup, "https://example.com")
        assert len(images) == 1
        assert images[0]["url"] == "https://example.com/images/photo.jpg"

    def test_skips_small_images(self):
        html = '<html><body><img src="https://example.com/small.jpg" width="50" height="50" /></body></html>'
        soup = BeautifulSoup(html, "html.parser")
        images = get_relevant_images(soup, "https://example.com")
        assert len(images) == 0

    def test_featured_class_high_score(self):
        html = '<html><body><img src="https://example.com/hero.jpg" class="hero" /></body></html>'
        soup = BeautifulSoup(html, "html.parser")
        images = get_relevant_images(soup, "https://example.com")
        assert len(images) == 1
        assert images[0]["score"] == 4

    def test_large_image_score(self):
        html = '<html><body><img src="https://example.com/big.jpg" width="2000" height="1000" /></body></html>'
        soup = BeautifulSoup(html, "html.parser")
        images = get_relevant_images(soup, "https://example.com")
        assert len(images) == 1
        assert images[0]["score"] == 3

    def test_max_10_images(self):
        imgs = "".join(f'<img src="https://example.com/img{i}.jpg" />' for i in range(20))
        html = f"<html><body>{imgs}</body></html>"
        soup = BeautifulSoup(html, "html.parser")
        images = get_relevant_images(soup, "https://example.com")
        assert len(images) <= 10

    def test_no_images(self):
        html = "<html><body><p>No images here</p></body></html>"
        soup = BeautifulSoup(html, "html.parser")
        images = get_relevant_images(soup, "https://example.com")
        assert images == []

    def test_images_sorted_by_score(self):
        html = """<html><body>
            <img src="https://example.com/small.jpg" width="800" height="500" />
            <img src="https://example.com/hero.jpg" class="hero" />
            <img src="https://example.com/big.jpg" width="2000" height="1000" />
        </body></html>"""
        soup = BeautifulSoup(html, "html.parser")
        images = get_relevant_images(soup, "https://example.com")
        scores = [img["score"] for img in images]
        assert scores == sorted(scores, reverse=True)
