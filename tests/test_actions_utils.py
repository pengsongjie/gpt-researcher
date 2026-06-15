"""Unit tests for gpt_researcher.actions.utils module."""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from gpt_researcher.actions.utils import (
    calculate_cost,
    create_cost_callback,
    format_token_count,
    safe_send_json,
    stream_output,
    update_cost,
)


class TestCalculateCost:
    def test_known_model_gpt35(self):
        cost = calculate_cost(1000, 1000, "gpt-3.5-turbo")
        assert cost == pytest.approx(0.004)

    def test_known_model_gpt4(self):
        cost = calculate_cost(1000, 0, "gpt-4")
        assert cost == pytest.approx(0.03)

    def test_known_model_gpt4o(self):
        cost = calculate_cost(1000, 1000, "gpt-4o")
        assert cost == pytest.approx(0.00002)

    def test_unknown_model_returns_default(self):
        cost = calculate_cost(1000, 1000, "unknown-model")
        assert cost == pytest.approx(0.0001)

    def test_zero_tokens(self):
        cost = calculate_cost(0, 0, "gpt-4")
        assert cost == 0.0

    def test_case_insensitive(self):
        cost = calculate_cost(1000, 0, "GPT-3.5-Turbo")
        assert cost == pytest.approx(0.002)

    def test_o3_mini_model(self):
        cost = calculate_cost(2000000, 0, "o3-mini")
        assert cost == pytest.approx(0.001)


class TestFormatTokenCount:
    def test_small_number(self):
        assert format_token_count(100) == "100"

    def test_thousands(self):
        assert format_token_count(1000) == "1,000"

    def test_millions(self):
        assert format_token_count(1000000) == "1,000,000"

    def test_zero(self):
        assert format_token_count(0) == "0"


class TestStreamOutput:
    @pytest.mark.asyncio
    async def test_with_websocket(self):
        ws = AsyncMock()
        await stream_output("logs", "test content", "output text", websocket=ws)
        ws.send_json.assert_called_once_with({
            "type": "logs",
            "content": "test content",
            "output": "output text",
            "metadata": None,
        })

    @pytest.mark.asyncio
    async def test_without_websocket(self):
        await stream_output("logs", "content", "output")

    @pytest.mark.asyncio
    async def test_images_type_no_log(self):
        ws = AsyncMock()
        await stream_output("images", "content", "output", websocket=ws)
        ws.send_json.assert_called_once()

    @pytest.mark.asyncio
    async def test_with_metadata(self):
        ws = AsyncMock()
        metadata = {"key": "value"}
        await stream_output("logs", "content", "output", websocket=ws, metadata=metadata)
        ws.send_json.assert_called_once_with({
            "type": "logs",
            "content": "content",
            "output": "output",
            "metadata": {"key": "value"},
        })


class TestSafeSendJson:
    @pytest.mark.asyncio
    async def test_successful_send(self):
        ws = AsyncMock()
        data = {"type": "test", "content": "hello"}
        await safe_send_json(ws, data)
        ws.send_json.assert_called_once_with(data)

    @pytest.mark.asyncio
    async def test_handles_connection_closed(self):
        ws = AsyncMock()
        ws.send_json.side_effect = Exception("connection closed")
        await safe_send_json(ws, {"type": "test"})

    @pytest.mark.asyncio
    async def test_handles_timeout(self):
        ws = AsyncMock()
        ws.send_json.side_effect = Exception("timeout occurred")
        await safe_send_json(ws, {"type": "test"})


class TestUpdateCost:
    @pytest.mark.asyncio
    async def test_sends_cost_data(self):
        ws = AsyncMock()
        await update_cost(100, 50, "gpt-4o", ws)
        ws.send_json.assert_called_once()
        call_data = ws.send_json.call_args[0][0]
        assert call_data["type"] == "cost"
        assert "total_tokens" in call_data["data"]
        assert "prompt_tokens" in call_data["data"]
        assert "completion_tokens" in call_data["data"]
        assert "total_cost" in call_data["data"]
        assert call_data["data"]["total_tokens"] == "150"
        assert call_data["data"]["prompt_tokens"] == "100"
        assert call_data["data"]["completion_tokens"] == "50"


class TestCreateCostCallback:
    def test_returns_callable(self):
        ws = AsyncMock()
        callback = create_cost_callback(ws)
        assert callable(callback)

    @pytest.mark.asyncio
    async def test_callback_calls_update_cost(self):
        ws = AsyncMock()
        callback = create_cost_callback(ws)
        await callback(100, 50, "gpt-4o")
        ws.send_json.assert_called_once()
