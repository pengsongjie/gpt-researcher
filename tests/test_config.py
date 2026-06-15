"""Unit tests for gpt_researcher.config.config module."""

import json
import os
import tempfile

import pytest
from unittest.mock import patch

from gpt_researcher.config.config import Config
from gpt_researcher.config.variables.default import DEFAULT_CONFIG


class TestLoadConfig:
    def test_load_default_no_path(self):
        config = Config.load_config(None)
        assert config == DEFAULT_CONFIG

    def test_load_from_json_file(self):
        custom = {"TOTAL_WORDS": 2000, "LANGUAGE": "french"}
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(custom, f)
            f.flush()
            config = Config.load_config(f.name)
        os.unlink(f.name)
        assert config["TOTAL_WORDS"] == 2000
        assert config["LANGUAGE"] == "french"
        # Keys from default should still be present
        assert "RETRIEVER" in config

    def test_nonexistent_path_returns_default(self):
        config = Config.load_config("/nonexistent/path.json")
        assert config == DEFAULT_CONFIG

    def test_load_from_env_var(self):
        custom = {"TOTAL_WORDS": 3000}
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(custom, f)
            f.flush()
            with patch.dict(os.environ, {"CONFIG_PATH": f.name}):
                config = Config.load_config(None)
        os.unlink(f.name)
        assert config["TOTAL_WORDS"] == 3000


class TestParseLlm:
    def test_valid_openai(self):
        provider, model = Config.parse_llm("openai:gpt-4o")
        assert provider == "openai"
        assert model == "gpt-4o"

    def test_valid_with_colon_in_model(self):
        provider, model = Config.parse_llm("ollama:llama3:latest")
        assert provider == "ollama"
        assert model == "llama3:latest"

    def test_none_input(self):
        provider, model = Config.parse_llm(None)
        assert provider is None
        assert model is None

    def test_no_colon_raises(self):
        with pytest.raises(ValueError, match="Set SMART_LLM or FAST_LLM"):
            Config.parse_llm("invalidstring")

    def test_unsupported_provider_raises(self):
        with pytest.raises(AssertionError, match="Unsupported"):
            Config.parse_llm("fake_provider:model")


class TestParseEmbedding:
    def test_valid_openai(self):
        provider, model = Config.parse_embedding("openai:text-embedding-3-small")
        assert provider == "openai"
        assert model == "text-embedding-3-small"

    def test_none_input(self):
        provider, model = Config.parse_embedding(None)
        assert provider is None
        assert model is None

    def test_no_colon_raises(self):
        with pytest.raises(ValueError, match="Set EMBEDDING"):
            Config.parse_embedding("invalidstring")


class TestParseReasoningEffort:
    def test_valid_medium(self):
        assert Config.parse_reasoning_effort("medium") == "medium"

    def test_valid_high(self):
        assert Config.parse_reasoning_effort("high") == "high"

    def test_valid_low(self):
        assert Config.parse_reasoning_effort("low") == "low"

    def test_none_returns_medium(self):
        assert Config.parse_reasoning_effort(None) == "medium"

    def test_invalid_raises(self):
        with pytest.raises(ValueError, match="Invalid reasoning effort"):
            Config.parse_reasoning_effort("ultra")


class TestConvertEnvValue:
    def test_bool_true(self):
        assert Config.convert_env_value("VERBOSE", "true", bool) is True
        assert Config.convert_env_value("VERBOSE", "1", bool) is True
        assert Config.convert_env_value("VERBOSE", "yes", bool) is True

    def test_bool_false(self):
        assert Config.convert_env_value("VERBOSE", "false", bool) is False
        assert Config.convert_env_value("VERBOSE", "no", bool) is False

    def test_int(self):
        assert Config.convert_env_value("TOTAL_WORDS", "5000", int) == 5000

    def test_float(self):
        assert Config.convert_env_value("TEMPERATURE", "0.7", float) == pytest.approx(0.7)

    def test_str(self):
        assert Config.convert_env_value("LANGUAGE", "english", str) == "english"

    def test_list_from_json(self):
        from typing import List, Dict, Any
        result = Config.convert_env_value("MCP_SERVERS", '[{"name": "a"}]', List[Dict[str, Any]])
        assert result == [{"name": "a"}]

    def test_dict_from_json(self):
        result = Config.convert_env_value("LLM_KWARGS", '{"key": "val"}', dict)
        assert result == {"key": "val"}

    def test_union_with_none(self):
        from typing import Union
        # When value is "none", str conversion succeeds first, so it returns "none" as string
        result = Config.convert_env_value("AGENT_ROLE", "none", Union[str, None])
        assert result == "none"

    def test_union_with_empty_returns_empty_string(self):
        from typing import Union
        # str conversion succeeds even for empty string
        result = Config.convert_env_value("AGENT_ROLE", "", Union[str, None])
        assert result == ""

    def test_union_with_value(self):
        from typing import Union
        result = Config.convert_env_value("AGENT_ROLE", "researcher", Union[str, None])
        assert result == "researcher"


class TestGetMcpServerConfig:
    def test_found(self):
        cfg = Config.__new__(Config)
        cfg.mcp_servers = [
            {"name": "server1", "url": "http://localhost:3000"},
            {"name": "server2", "url": "http://localhost:4000"},
        ]
        result = cfg.get_mcp_server_config("server1")
        assert result["url"] == "http://localhost:3000"

    def test_not_found(self):
        cfg = Config.__new__(Config)
        cfg.mcp_servers = [{"name": "server1"}]
        assert cfg.get_mcp_server_config("nonexistent") == {}

    def test_empty_name(self):
        cfg = Config.__new__(Config)
        cfg.mcp_servers = [{"name": "server1"}]
        assert cfg.get_mcp_server_config("") == {}

    def test_empty_servers(self):
        cfg = Config.__new__(Config)
        cfg.mcp_servers = []
        assert cfg.get_mcp_server_config("server1") == {}

    def test_none_servers(self):
        cfg = Config.__new__(Config)
        cfg.mcp_servers = None
        assert cfg.get_mcp_server_config("server1") == {}


class TestListAvailableConfigs:
    def test_includes_default(self):
        configs = Config.list_available_configs()
        assert "default" in configs
