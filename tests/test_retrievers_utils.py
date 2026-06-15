"""Unit tests for gpt_researcher.retrievers.utils module."""

import pytest
from unittest.mock import AsyncMock, patch

from gpt_researcher.retrievers.utils import (
    VALID_RETRIEVERS,
    check_pkg,
    get_all_retriever_names,
    stream_output,
)


class TestCheckPkg:
    def test_installed_package(self):
        check_pkg("os")

    def test_missing_package_raises(self):
        with pytest.raises(ImportError, match="pip install"):
            check_pkg("nonexistent_package_xyz_123")

    def test_error_message_kebab_case(self):
        with pytest.raises(ImportError, match="nonexistent-package"):
            check_pkg("nonexistent_package")


class TestValidRetrievers:
    def test_contains_tavily(self):
        assert "tavily" in VALID_RETRIEVERS

    def test_contains_duckduckgo(self):
        assert "duckduckgo" in VALID_RETRIEVERS

    def test_contains_google(self):
        assert "google" in VALID_RETRIEVERS

    def test_is_list(self):
        assert isinstance(VALID_RETRIEVERS, list)


class TestGetAllRetrieverNames:
    def test_returns_list(self):
        names = get_all_retriever_names()
        assert isinstance(names, list)

    def test_includes_known_retrievers(self):
        names = get_all_retriever_names()
        assert "tavily" in names
        assert "google" in names
        assert "duckduckgo" in names

    def test_excludes_pycache(self):
        names = get_all_retriever_names()
        assert "__pycache__" not in names

    def test_excludes_init(self):
        names = get_all_retriever_names()
        for name in names:
            assert not name.startswith("__")


class TestStreamOutput:
    @pytest.mark.asyncio
    async def test_with_websocket(self):
        ws = AsyncMock()
        await stream_output("info", "step1", "hello", websocket=ws)
        ws.send_json.assert_called_once_with({
            "type": "info",
            "step": "step1",
            "content": "hello",
        })

    @pytest.mark.asyncio
    async def test_with_data(self):
        ws = AsyncMock()
        await stream_output("info", "step1", "hello", websocket=ws, with_data=True, data={"key": "val"})
        ws.send_json.assert_called_once_with({
            "type": "info",
            "step": "step1",
            "content": "hello",
            "data": {"key": "val"},
        })

    @pytest.mark.asyncio
    async def test_no_websocket_does_nothing(self):
        await stream_output("info", "step1", "hello")

    @pytest.mark.asyncio
    async def test_websocket_error_handled(self):
        ws = AsyncMock()
        ws.send_json.side_effect = Exception("connection error")
        await stream_output("info", "step1", "hello", websocket=ws)
