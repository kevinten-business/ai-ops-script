"""Alert trend analysis script."""

from typing import Any, Dict, List, Optional

from src.base import Script
from src.llm_client import LLMClient, MockLLMClient
from src.models import AnalysisResult, Issue, ScriptResult, Severity


class BigEyesTeamAnalyser(Script):
    """Team alert trend analysis with anomaly detection and AI insights."""

    def __init__(self, llm_client: Optional[LLMClient] = None):
        super().__init__()
        self.llm_client = llm_client or MockLLMClient()

    def script_name(self) -> str:
        return "bigeyes_team_analyser"

    def execute(self, params: Optional[Dict[str, Any]] = None) -> ScriptResult:
        params = params or {}
        team_name = params.get("team_name", "default")

        # 1. Collect alert data
        alert_data = self.collect_alert_data(team_name)

        # 2. Preprocess
        cleaned_data = self.preprocess_alert_data(alert_data)

        # 3. Trend analysis
        trends = self.analyze_trends(cleaned_data)

        # 4. Anomaly detection
        anomalies = self.detect_anomalies(trends)

        # 5. Generate issues from anomalies
        issues = self._anomalies_to_issues(anomalies)

        # 6. AI insights
        analysis = self.generate_ai_insights(anomalies) if anomalies else None

        return ScriptResult(
            script_name=self.script_name(),
            success=True,
            issues=issues,
            analysis=analysis,
            summary=f"Team {team_name}: {len(trends)} trends, {len(anomalies)} anomalies",
            metadata={"team": team_name, "trends": trends, "anomalies": anomalies},
        )

    def collect_alert_data(self, team_name: str) -> List[Dict[str, Any]]:
        """Collect alert data for a team from monitoring systems."""
        return [
            {"alert_name": "CPU_High", "count": 25, "trend": "increasing", "severity": "high"},
            {"alert_name": "Memory_Warning", "count": 12, "trend": "stable", "severity": "normal"},
            {"alert_name": "Disk_Full", "count": 3, "trend": "decreasing", "severity": "normal"},
            {"alert_name": "API_Latency", "count": 45, "trend": "increasing", "severity": "high"},
        ]

    def preprocess_alert_data(self, raw_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Clean and normalize alert data."""
        cleaned = []
        for entry in raw_data:
            cleaned.append({
                "name": entry.get("alert_name", "unknown"),
                "count": max(0, entry.get("count", 0)),
                "trend": entry.get("trend", "unknown"),
                "severity": entry.get("severity", "normal"),
            })
        return cleaned

    def analyze_trends(self, cleaned_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Identify trends in alert data."""
        trends = []
        for entry in cleaned_data:
            trend_info = {
                "name": entry["name"],
                "direction": entry["trend"],
                "alert_count": entry["count"],
                "is_concerning": entry["trend"] == "increasing" and entry["count"] > 10,
            }
            trends.append(trend_info)
        return trends

    def detect_anomalies(self, trends: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detect anomalous patterns in trends."""
        return [t for t in trends if t.get("is_concerning")]

    def _anomalies_to_issues(self, anomalies: List[Dict[str, Any]]) -> List[Issue]:
        """Convert detected anomalies to Issue objects."""
        issues = []
        for anomaly in anomalies:
            count = anomaly.get("alert_count", 0)
            severity = Severity.ULTRA_HIGH if count >= 40 else Severity.HIGH
            issues.append(Issue(
                title=f"Anomaly: {anomaly['name']} trending {anomaly['direction']}",
                description=f"Alert count: {count}, trend: {anomaly['direction']}",
                severity=severity,
                source=anomaly["name"],
                count=count,
            ))
        return issues

    def generate_ai_insights(self, anomalies: List[Dict[str, Any]]) -> AnalysisResult:
        """Generate AI-powered insights from detected anomalies."""
        error_data = {
            "anomaly_count": len(anomalies),
            "details": "; ".join(f"{a['name']} (count={a['alert_count']})" for a in anomalies),
        }
        prompt = self.llm_client.build_prompt(error_data, context={"analysis_type": "alert_trend"})
        return self.llm_client.analyze(prompt)
