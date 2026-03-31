"""Tests for LLM client abstraction."""

import pytest

from src.llm_client import LLMClient, MockLLMClient
from src.models import AnalysisResult


class TestMockLLMClient:
    def test_analyze_returns_result(self):
        client = MockLLMClient()
        result = client.analyze("test prompt")
        assert isinstance(result, AnalysisResult)
        assert result.root_cause != ""
        assert result.confidence_score == 0.75

    def test_custom_confidence(self):
        client = MockLLMClient(default_confidence=0.9)
        result = client.analyze("test")
        assert result.confidence_score == 0.9

    def test_recommendations_not_empty(self):
        client = MockLLMClient()
        result = client.analyze("test")
        assert len(result.recommendations) > 0

    def test_call_history_tracked(self):
        client = MockLLMClient()
        client.analyze("prompt 1")
        client.analyze("prompt 2")
        assert len(client.call_history) == 2
        assert client.call_history[0] == "prompt 1"

    def test_build_prompt(self):
        client = MockLLMClient()
        prompt = client.build_prompt(
            error_data={"error_rate": "5%", "service": "api-gateway"},
            context={"environment": "production"},
        )
        assert "error_rate" in prompt
        assert "api-gateway" in prompt
        assert "production" in prompt

    def test_cannot_instantiate_abc(self):
        with pytest.raises(TypeError):
            LLMClient()
