"""Unit tests for gpt_researcher.actions.retriever module."""

import pytest
from unittest.mock import MagicMock, patch

from gpt_researcher.actions.retriever import (
    get_default_retriever,
    get_retriever,
    get_retrievers,
)


class TestGetRetriever:
    def test_google(self):
        cls = get_retriever("google")
        assert cls is not None
        assert cls.__name__ == "GoogleSearch"

    def test_tavily(self):
        cls = get_retriever("tavily")
        assert cls is not None
        assert cls.__name__ == "TavilySearch"

    def test_duckduckgo(self):
        cls = get_retriever("duckduckgo")
        assert cls is not None
        assert cls.__name__ == "Duckduckgo"

    def test_bing(self):
        cls = get_retriever("bing")
        assert cls is not None
        assert cls.__name__ == "BingSearch"

    def test_arxiv(self):
        cls = get_retriever("arxiv")
        assert cls is not None
        assert cls.__name__ == "ArxivSearch"

    def test_searx(self):
        cls = get_retriever("searx")
        assert cls is not None
        assert cls.__name__ == "SearxSearch"

    def test_searchapi(self):
        cls = get_retriever("searchapi")
        assert cls is not None
        assert cls.__name__ == "SearchApiSearch"

    def test_serpapi(self):
        cls = get_retriever("serpapi")
        assert cls is not None
        assert cls.__name__ == "SerpApiSearch"

    def test_serper(self):
        cls = get_retriever("serper")
        assert cls is not None
        assert cls.__name__ == "SerperSearch"

    def test_exa(self):
        cls = get_retriever("exa")
        assert cls is not None
        assert cls.__name__ == "ExaSearch"

    def test_semantic_scholar(self):
        cls = get_retriever("semantic_scholar")
        assert cls is not None
        assert cls.__name__ == "SemanticScholarSearch"

    def test_pubmed_central(self):
        cls = get_retriever("pubmed_central")
        assert cls is not None
        assert cls.__name__ == "PubMedCentralSearch"

    def test_custom(self):
        cls = get_retriever("custom")
        assert cls is not None
        assert cls.__name__ == "CustomRetriever"

    def test_bocha(self):
        cls = get_retriever("bocha")
        assert cls is not None
        assert cls.__name__ == "BoChaSearch"

    def test_xquik(self):
        cls = get_retriever("xquik")
        assert cls is not None
        assert cls.__name__ == "XquikSearch"

    def test_mcp(self):
        cls = get_retriever("mcp")
        # MCP may not be available on all platforms
        if cls is not None:
            assert cls.__name__ == "MCPRetriever"

    def test_unknown_returns_none(self):
        assert get_retriever("nonexistent") is None

    def test_empty_string_returns_none(self):
        assert get_retriever("") is None


class TestGetDefaultRetriever:
    def test_returns_tavily(self):
        cls = get_default_retriever()
        assert cls.__name__ == "TavilySearch"


class TestGetRetrievers:
    def test_from_headers_multiple(self):
        headers = {"retrievers": "tavily,duckduckgo"}
        cfg = MagicMock()
        result = get_retrievers(headers, cfg)
        assert len(result) == 2
        assert result[0].__name__ == "TavilySearch"
        assert result[1].__name__ == "Duckduckgo"

    def test_from_headers_single(self):
        headers = {"retriever": "google"}
        cfg = MagicMock()
        result = get_retrievers(headers, cfg)
        assert len(result) == 1
        assert result[0].__name__ == "GoogleSearch"

    def test_from_config_list(self):
        headers = {}
        cfg = MagicMock()
        cfg.retrievers = ["bing", "arxiv"]
        result = get_retrievers(headers, cfg)
        assert len(result) == 2
        assert result[0].__name__ == "BingSearch"
        assert result[1].__name__ == "ArxivSearch"

    def test_from_config_string(self):
        headers = {}
        cfg = MagicMock()
        cfg.retrievers = "serper, exa"
        result = get_retrievers(headers, cfg)
        assert len(result) == 2
        assert result[0].__name__ == "SerperSearch"
        assert result[1].__name__ == "ExaSearch"

    def test_invalid_retriever_falls_back_to_default(self):
        headers = {"retriever": "nonexistent"}
        cfg = MagicMock()
        result = get_retrievers(headers, cfg)
        assert len(result) == 1
        assert result[0].__name__ == "TavilySearch"

    def test_headers_take_priority_over_config(self):
        headers = {"retriever": "bing"}
        cfg = MagicMock()
        cfg.retrievers = ["google"]
        result = get_retrievers(headers, cfg)
        assert len(result) == 1
        assert result[0].__name__ == "BingSearch"
