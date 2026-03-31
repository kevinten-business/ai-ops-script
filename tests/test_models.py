"""Tests for data models."""

from src.models import (
    AnalysisResult,
    Issue,
    NotificationTarget,
    ScriptResult,
    Severity,
    TeamConfig,
)


class TestSeverity:
    def test_severity_values(self):
        assert Severity.NORMAL.value == "normal"
        assert Severity.HIGH.value == "high"
        assert Severity.ULTRA_HIGH.value == "ultra_high"

    def test_severity_from_value(self):
        assert Severity("normal") == Severity.NORMAL
        assert Severity("high") == Severity.HIGH
        assert Severity("ultra_high") == Severity.ULTRA_HIGH


class TestTeamConfig:
    def test_from_dict(self):
        data = {
            "teamName": "TeamAlpha",
            "teamConfig": "alpha_apps.json",
            "teamGroup": "group_alpha",
            "teamHighBot": "bot_token",
            "teamParentId": "parent_id",
        }
        config = TeamConfig.from_dict(data)
        assert config.team_name == "TeamAlpha"
        assert config.team_config == "alpha_apps.json"
        assert config.team_group == "group_alpha"
        assert config.team_high_bot == "bot_token"
        assert config.team_parent_id == "parent_id"

    def test_from_dict_optional_fields(self):
        data = {"teamName": "Minimal"}
        config = TeamConfig.from_dict(data)
        assert config.team_name == "Minimal"
        assert config.team_high_bot == ""


class TestIssue:
    def test_create_issue(self):
        issue = Issue(
            title="High Error Rate",
            description="Error rate exceeded 5%",
            severity=Severity.HIGH,
            source="app-service",
            count=42,
        )
        assert issue.title == "High Error Rate"
        assert issue.severity == Severity.HIGH
        assert issue.count == 42

    def test_issue_defaults(self):
        issue = Issue(title="Test", description="Desc", severity=Severity.NORMAL)
        assert issue.source == ""
        assert issue.count == 1
        assert issue.metadata == {}


class TestAnalysisResult:
    def test_create_analysis(self):
        result = AnalysisResult(
            root_cause="Memory leak in cache layer",
            impact_assessment="Affects 30% of requests",
            recommendations=["Increase memory limit", "Add cache eviction"],
            confidence_score=0.85,
        )
        assert result.root_cause == "Memory leak in cache layer"
        assert len(result.recommendations) == 2
        assert result.confidence_score == 0.85


class TestScriptResult:
    def test_successful_result(self):
        result = ScriptResult(
            script_name="error_analysis",
            success=True,
            summary="Found 3 issues",
        )
        assert result.success is True
        assert result.issues == []
        assert result.analysis is None

    def test_result_with_issues(self):
        issue = Issue(title="Test", description="Desc", severity=Severity.NORMAL)
        result = ScriptResult(
            script_name="test",
            success=True,
            issues=[issue],
        )
        assert len(result.issues) == 1


class TestNotificationTarget:
    def test_create_target(self):
        target = NotificationTarget(
            channel="ops-alerts",
            bot_token="token123",
            mention_users=["user1", "user2"],
        )
        assert target.channel == "ops-alerts"
        assert len(target.mention_users) == 2
