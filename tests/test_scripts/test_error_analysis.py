"""Tests for error analysis scripts."""

from src.llm_client import MockLLMClient
from src.models import Severity
from src.notification import NotificationRouter
from src.scripts.error_analysis import AppErrorDayScript, AppErrorMgTeamScript


class TestAppErrorDayScript:
    def test_execute_returns_issues(self):
        script = AppErrorDayScript()
        result = script.execute()
        assert result.success is True
        assert len(result.issues) > 0

    def test_severity_classification(self):
        script = AppErrorDayScript()
        result = script.execute()
        severities = {i.severity for i in result.issues}
        # With sample data: 150 count = ultra_high, 45 = high, 8 = normal
        assert Severity.ULTRA_HIGH in severities
        assert Severity.HIGH in severities
        assert Severity.NORMAL in severities

    def test_llm_analysis_for_high_issues(self):
        client = MockLLMClient()
        script = AppErrorDayScript(llm_client=client)
        result = script.execute({"enable_llm": True})
        assert result.analysis is not None
        assert len(client.call_history) == 1

    def test_no_llm_when_disabled(self):
        client = MockLLMClient()
        script = AppErrorDayScript(llm_client=client)
        result = script.execute({"enable_llm": False})
        assert result.analysis is None
        assert len(client.call_history) == 0

    def test_script_name(self):
        assert AppErrorDayScript().script_name() == "app_error_day"


class TestAppErrorMgTeamScript:
    def test_execute_without_config_loader(self):
        script = AppErrorMgTeamScript()
        result = script.execute()
        assert result.success is True
        # No teams loaded = no issues
        assert len(result.issues) == 0

    def test_execute_with_teams(self, tmp_config_dir):
        from src.config import ConfigLoader
        loader = ConfigLoader(config_dir=str(tmp_config_dir))
        script = AppErrorMgTeamScript(config_loader=loader, max_workers=2)
        result = script.execute()
        assert result.success is True
        assert len(result.issues) > 0
        assert "2 teams" in result.summary

    def test_notification_routing(self, tmp_config_dir):
        from src.config import ConfigLoader
        loader = ConfigLoader(config_dir=str(tmp_config_dir))
        router = NotificationRouter(enabled=True)
        script = AppErrorMgTeamScript(
            config_loader=loader,
            notification_router=router,
            max_workers=2,
        )
        script.execute()
        assert len(router.sent) > 0

    def test_script_name(self):
        assert AppErrorMgTeamScript().script_name() == "app_error_mg_team"
