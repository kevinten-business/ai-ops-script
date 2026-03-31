"""Tests for log tracer script with RAG."""

from src.llm_client import MockLLMClient
from src.models import Severity
from src.scripts.log_tracer import KnowledgeBase, LogTracerScript


class TestKnowledgeBase:
    def test_add_and_search(self):
        kb = KnowledgeBase()
        kb.add({"title": "Database timeout fix", "content": "Increase connection pool size"})
        kb.add({"title": "Memory leak guide", "content": "Check heap usage"})
        results = kb.search("database timeout")
        assert len(results) >= 1
        assert results[0]["title"] == "Database timeout fix"

    def test_search_empty_kb(self):
        kb = KnowledgeBase()
        results = kb.search("anything")
        assert results == []

    def test_search_top_k(self):
        kb = KnowledgeBase()
        for i in range(10):
            kb.add({"title": f"Entry {i} about error", "content": "error details"})
        results = kb.search("error", top_k=3)
        assert len(results) == 3


class TestLogTracerScript:
    def test_execute_returns_result(self):
        script = LogTracerScript()
        result = script.execute({"trace_id": "abc-123", "service": "api"})
        assert result.success is True
        assert result.metadata["trace_id"] == "abc-123"

    def test_correlates_error_events(self):
        script = LogTracerScript()
        result = script.execute()
        # Sample data has 2 ERROR entries
        assert len(result.issues) == 2
        for issue in result.issues:
            assert issue.severity == Severity.HIGH

    def test_rag_context_integration(self):
        kb = KnowledgeBase()
        kb.add({"title": "Database timeout fix", "content": "Increase pool connections"})
        client = MockLLMClient()
        script = LogTracerScript(llm_client=client, knowledge_base=kb)
        result = script.execute()
        assert result.analysis is not None
        assert result.metadata["kb_matches"] > 0

    def test_analysis_without_kb(self):
        client = MockLLMClient()
        script = LogTracerScript(llm_client=client)
        result = script.execute()
        assert result.analysis is not None

    def test_script_name(self):
        assert LogTracerScript().script_name() == "log_tracer"
