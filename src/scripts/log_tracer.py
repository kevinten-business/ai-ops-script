"""Log tracing script with RAG knowledge integration."""

from typing import Any, Dict, List, Optional

from src.base import Script
from src.llm_client import LLMClient, MockLLMClient
from src.models import AnalysisResult, Issue, ScriptResult, Severity


class KnowledgeBase:
    """Simple in-memory knowledge base for RAG (Retrieval Augmented Generation)."""

    def __init__(self):
        self.entries: List[Dict[str, Any]] = []

    def add(self, entry: Dict[str, Any]) -> None:
        self.entries.append(entry)

    def search(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """Search knowledge base for relevant entries (keyword matching)."""
        results = []
        query_lower = query.lower()
        for entry in self.entries:
            text = f"{entry.get('title', '')} {entry.get('content', '')}".lower()
            # Simple relevance: count query word matches
            score = sum(1 for word in query_lower.split() if word in text)
            if score > 0:
                results.append({**entry, "_score": score})
        results.sort(key=lambda x: x["_score"], reverse=True)
        return results[:top_k]


class LogTracerScript(Script):
    """Trace log entries and correlate with knowledge base for context-enriched analysis."""

    def __init__(
        self,
        llm_client: Optional[LLMClient] = None,
        knowledge_base: Optional[KnowledgeBase] = None,
    ):
        super().__init__()
        self.llm_client = llm_client or MockLLMClient()
        self.knowledge_base = knowledge_base or KnowledgeBase()

    def script_name(self) -> str:
        return "log_tracer"

    def execute(self, params: Optional[Dict[str, Any]] = None) -> ScriptResult:
        params = params or {}
        trace_id = params.get("trace_id", "")
        service = params.get("service", "")

        # 1. Collect trace logs
        trace_logs = self.collect_trace_logs(trace_id, service)

        # 2. Correlate events
        correlated = self.correlate_events(trace_logs)

        # 3. Search knowledge base for similar past issues
        kb_context = self.search_knowledge(correlated)

        # 4. LLM analysis with RAG context
        analysis = self.analyze_with_rag(correlated, kb_context)

        # 5. Build issues
        issues = self._build_issues(correlated)

        return ScriptResult(
            script_name=self.script_name(),
            success=True,
            issues=issues,
            analysis=analysis,
            summary=f"Traced {len(trace_logs)} log entries, {len(correlated)} correlated events",
            metadata={"trace_id": trace_id, "kb_matches": len(kb_context)},
        )

    def collect_trace_logs(self, trace_id: str, service: str) -> List[Dict[str, Any]]:
        """Collect log entries for a given trace ID or service."""
        return [
            {"timestamp": "2025-01-01T10:00:00", "level": "INFO", "message": "Request received", "service": service or "gateway"},
            {"timestamp": "2025-01-01T10:00:01", "level": "ERROR", "message": "Database connection timeout", "service": "db-proxy"},
            {"timestamp": "2025-01-01T10:00:02", "level": "ERROR", "message": "Request failed: upstream timeout", "service": service or "gateway"},
        ]

    def correlate_events(self, trace_logs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Correlate related log events into a chain."""
        errors = [log for log in trace_logs if log.get("level") in ("ERROR", "FATAL")]
        return errors

    def search_knowledge(self, events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Search knowledge base for context related to the events."""
        if not events:
            return []
        query = " ".join(e.get("message", "") for e in events)
        return self.knowledge_base.search(query)

    def analyze_with_rag(
        self, events: List[Dict[str, Any]], kb_context: List[Dict[str, Any]]
    ) -> AnalysisResult:
        """Perform LLM analysis enriched with knowledge base context."""
        error_data = {
            "event_count": len(events),
            "events": "; ".join(e.get("message", "") for e in events),
        }
        context = {}
        if kb_context:
            context["knowledge_base"] = "; ".join(
                kb.get("title", "") for kb in kb_context
            )
        prompt = self.llm_client.build_prompt(error_data, context)
        return self.llm_client.analyze(prompt, context)

    def _build_issues(self, correlated: List[Dict[str, Any]]) -> List[Issue]:
        """Convert correlated error events to issues."""
        issues = []
        for event in correlated:
            issues.append(Issue(
                title=event.get("message", "Unknown error"),
                description=f"Service: {event.get('service', 'unknown')}, Time: {event.get('timestamp', '')}",
                severity=Severity.HIGH if event.get("level") == "ERROR" else Severity.ULTRA_HIGH,
                source=event.get("service", ""),
            ))
        return issues
