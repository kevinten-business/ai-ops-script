"""Tests for alert trend analysis script."""

from src.llm_client import MockLLMClient
from src.models import Severity
from src.scripts.alert_analysis import BigEyesTeamAnalyser


class TestBigEyesTeamAnalyser:
    def test_execute_returns_result(self):
        script = BigEyesTeamAnalyser()
        result = script.execute({"team_name": "alpha"})
        assert result.success is True
        assert "alpha" in result.summary

    def test_detects_anomalies(self):
        script = BigEyesTeamAnalyser()
        result = script.execute()
        # Sample data has 2 increasing trends with count > 10
        assert len(result.issues) == 2

    def test_anomaly_severity(self):
        script = BigEyesTeamAnalyser()
        result = script.execute()
        severities = [i.severity for i in result.issues]
        # API_Latency count=45 -> ULTRA_HIGH, CPU_High count=25 -> HIGH
        assert Severity.ULTRA_HIGH in severities
        assert Severity.HIGH in severities

    def test_ai_insights_generated(self):
        client = MockLLMClient()
        script = BigEyesTeamAnalyser(llm_client=client)
        result = script.execute()
        assert result.analysis is not None
        assert len(client.call_history) == 1

    def test_preprocess_cleans_data(self):
        script = BigEyesTeamAnalyser()
        raw = [{"alert_name": "Test", "count": -5, "trend": "stable", "severity": "normal"}]
        cleaned = script.preprocess_alert_data(raw)
        assert cleaned[0]["count"] == 0  # Negative counts clamped to 0

    def test_script_name(self):
        assert BigEyesTeamAnalyser().script_name() == "bigeyes_team_analyser"

    def test_trends_metadata(self):
        script = BigEyesTeamAnalyser()
        result = script.execute()
        assert "trends" in result.metadata
        assert len(result.metadata["trends"]) == 4
