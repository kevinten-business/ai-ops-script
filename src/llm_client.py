"""LLM client abstraction for AI-powered analysis."""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from src.models import AnalysisResult


class LLMClient(ABC):
    """Abstract LLM client interface."""

    @abstractmethod
    def analyze(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> AnalysisResult:
        """Perform analysis using the LLM."""
        pass

    def build_prompt(self, error_data: Dict[str, Any], context: Optional[Dict[str, Any]] = None) -> str:
        """Build an analysis prompt from error data and context."""
        parts = ["Analyze the following operational data and provide root cause analysis:\n"]
        for key, value in error_data.items():
            parts.append(f"- {key}: {value}")
        if context:
            parts.append("\nAdditional context:")
            for key, value in context.items():
                parts.append(f"- {key}: {value}")
        parts.append("\nProvide: root cause, impact assessment, and recommendations.")
        return "\n".join(parts)


class MockLLMClient(LLMClient):
    """Mock LLM client for testing and development."""

    def __init__(self, default_confidence: float = 0.75):
        self.default_confidence = default_confidence
        self.call_history: List[str] = []

    def analyze(self, prompt: str, context: Optional[Dict[str, Any]] = None) -> AnalysisResult:
        self.call_history.append(prompt)
        return AnalysisResult(
            root_cause="Mock root cause analysis based on provided data",
            impact_assessment="Mock impact: moderate, affecting standard operations",
            recommendations=["Review error patterns", "Check resource utilization", "Update monitoring thresholds"],
            confidence_score=self.default_confidence,
        )
