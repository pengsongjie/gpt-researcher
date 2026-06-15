"""Unit tests for gpt_researcher.actions.markdown_processing module."""

import pytest
from gpt_researcher.actions.markdown_processing import (
    extract_headers,
    extract_sections,
    table_of_contents,
    add_references,
)


class TestExtractHeaders:
    def test_single_header(self):
        md = "# Hello"
        headers = extract_headers(md)
        assert len(headers) == 1
        assert headers[0]["text"] == "Hello"
        assert headers[0]["level"] == 1

    def test_nested_headers(self):
        md = "# Title\n## Subtitle\n### Sub-subtitle"
        headers = extract_headers(md)
        assert len(headers) == 1
        assert headers[0]["text"] == "Title"
        assert "children" in headers[0]
        assert headers[0]["children"][0]["text"] == "Subtitle"
        assert "children" in headers[0]["children"][0]
        assert headers[0]["children"][0]["children"][0]["text"] == "Sub-subtitle"

    def test_sibling_headers(self):
        md = "## A\n## B\n## C"
        headers = extract_headers(md)
        assert len(headers) == 3
        assert [h["text"] for h in headers] == ["A", "B", "C"]

    def test_empty_string(self):
        headers = extract_headers("")
        assert headers == []

    def test_no_headers(self):
        md = "Just some plain text without any headers."
        headers = extract_headers(md)
        assert headers == []

    def test_mixed_levels(self):
        md = "# H1\n## H2a\n## H2b\n# H1b\n## H2c"
        headers = extract_headers(md)
        assert len(headers) == 2
        assert headers[0]["text"] == "H1"
        assert len(headers[0]["children"]) == 2
        assert headers[1]["text"] == "H1b"
        assert len(headers[1]["children"]) == 1


class TestExtractSections:
    def test_single_section(self):
        md = "# Title\nSome content here."
        sections = extract_sections(md)
        assert len(sections) == 1
        assert sections[0]["section_title"] == "Title"
        assert "Some content here" in sections[0]["written_content"]

    def test_multiple_sections(self):
        md = "## Intro\nIntro text\n## Body\nBody text\n## Conclusion\nConclusion text"
        sections = extract_sections(md)
        assert len(sections) == 3
        assert sections[0]["section_title"] == "Intro"
        assert sections[1]["section_title"] == "Body"
        assert sections[2]["section_title"] == "Conclusion"

    def test_empty_content_skipped(self):
        md = "## EmptySection\n## HasContent\nActual content"
        sections = extract_sections(md)
        titles = [s["section_title"] for s in sections]
        assert "HasContent" in titles

    def test_empty_string(self):
        sections = extract_sections("")
        assert sections == []


class TestTableOfContents:
    def test_basic_toc(self):
        md = "# First\n## Second\n# Third"
        toc = table_of_contents(md)
        assert "## Table of Contents" in toc
        assert "- First" in toc
        assert "- Second" in toc
        assert "- Third" in toc

    def test_nested_indentation(self):
        md = "# Parent\n## Child"
        toc = table_of_contents(md)
        assert "    - Child" in toc

    def test_empty_string_returns_toc_header(self):
        toc = table_of_contents("")
        assert "## Table of Contents" in toc


class TestAddReferences:
    def test_basic_references(self):
        report = "# Report\nSome content"
        urls = {"https://example.com", "https://test.org"}
        result = add_references(report, urls)
        assert "## References" in result
        assert "https://example.com" in result
        assert "https://test.org" in result

    def test_empty_urls(self):
        report = "# Report"
        result = add_references(report, set())
        assert "## References" in result
        assert result.startswith("# Report")

    def test_url_format(self):
        report = "Content"
        urls = {"https://example.com"}
        result = add_references(report, urls)
        assert "- [https://example.com](https://example.com)" in result

    def test_preserves_original_report(self):
        report = "# My Report\n\nSome important content."
        urls = {"https://example.com"}
        result = add_references(report, urls)
        assert result.startswith(report)
