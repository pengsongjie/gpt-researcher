"""Unit tests for gpt_researcher.utils.costs module."""

import pytest

from gpt_researcher.utils.costs import (
    EMBEDDING_COST,
    ENCODING_MODEL,
    IMAGE_INFERENCE_COST,
    INPUT_COST_PER_TOKEN,
    OUTPUT_COST_PER_TOKEN,
    estimate_embedding_cost,
    estimate_llm_cost,
)


class TestConstants:
    def test_encoding_model(self):
        assert ENCODING_MODEL == "o200k_base"

    def test_input_cost(self):
        assert INPUT_COST_PER_TOKEN == 0.000005

    def test_output_cost(self):
        assert OUTPUT_COST_PER_TOKEN == 0.000015

    def test_image_cost(self):
        assert IMAGE_INFERENCE_COST == 0.003825

    def test_embedding_cost(self):
        assert EMBEDDING_COST == pytest.approx(0.02 / 1000000)


class TestEstimateLlmCost:
    def test_empty_strings(self):
        cost = estimate_llm_cost("", "")
        assert cost == 0.0

    def test_returns_positive_for_nonempty(self):
        cost = estimate_llm_cost("Hello, how are you?", "I am fine, thank you.")
        assert cost > 0

    def test_output_costs_more_per_token(self):
        same_text = "Hello world this is a test."
        cost_as_input = estimate_llm_cost(same_text, "")
        cost_as_output = estimate_llm_cost("", same_text)
        assert cost_as_output > cost_as_input

    def test_longer_text_costs_more(self):
        short = "Hi"
        long = "This is a much longer piece of text that should cost more tokens."
        cost_short = estimate_llm_cost(short, short)
        cost_long = estimate_llm_cost(long, long)
        assert cost_long > cost_short

    def test_deterministic(self):
        cost1 = estimate_llm_cost("test input", "test output")
        cost2 = estimate_llm_cost("test input", "test output")
        assert cost1 == cost2


class TestEstimateEmbeddingCost:
    def test_empty_docs(self):
        cost = estimate_embedding_cost("text-embedding-3-small", [])
        assert cost == 0.0

    def test_returns_positive_for_nonempty(self):
        docs = ["Hello world", "Testing embedding costs"]
        cost = estimate_embedding_cost("text-embedding-3-small", docs)
        assert cost > 0

    def test_more_docs_costs_more(self):
        docs_few = ["Hello"]
        docs_many = ["Hello", "World", "This is another document", "And another"]
        cost_few = estimate_embedding_cost("text-embedding-3-small", docs_few)
        cost_many = estimate_embedding_cost("text-embedding-3-small", docs_many)
        assert cost_many > cost_few

    def test_deterministic(self):
        docs = ["test document"]
        cost1 = estimate_embedding_cost("text-embedding-3-small", docs)
        cost2 = estimate_embedding_cost("text-embedding-3-small", docs)
        assert cost1 == cost2
