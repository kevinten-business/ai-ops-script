"""Tests for utility scripts."""

from src.config import ConfigLoader
from src.models import Severity
from src.scripts.utils_script import ConfigCheckScript, TimeUtilScript


class TestTimeUtilScript:
    def test_current_time(self):
        script = TimeUtilScript()
        result = script.execute({"action": "current_time"})
        assert result.success is True
        assert "iso" in result.metadata["result"]

    def test_time_range(self):
        script = TimeUtilScript()
        result = script.execute({"action": "time_range", "range": "3days"})
        assert result.success is True
        data = result.metadata["result"]
        assert "start" in data
        assert "end" in data
        assert data["range"] == "3days"

    def test_format_timestamp(self):
        script = TimeUtilScript()
        result = script.execute({
            "action": "format",
            "timestamp": "2025-06-15T10:30:00",
            "format": "%Y/%m/%d",
        })
        assert result.success is True
        assert result.summary == "2025/06/15"

    def test_unknown_action(self):
        script = TimeUtilScript()
        result = script.execute({"action": "invalid"})
        assert result.success is False

    def test_script_name(self):
        assert TimeUtilScript().script_name() == "time_util"

    def test_calculate_time_range_hours(self):
        data = TimeUtilScript.calculate_time_range("2hours")
        assert data["range"] == "2hours"


class TestConfigCheckScript:
    def test_no_loader(self):
        script = ConfigCheckScript()
        result = script.execute()
        assert result.success is False

    def test_valid_config(self, tmp_config_dir):
        loader = ConfigLoader(config_dir=str(tmp_config_dir))
        script = ConfigCheckScript(config_loader=loader)
        result = script.execute()
        assert result.success is True

    def test_missing_config_raises_issue(self, tmp_path):
        loader = ConfigLoader(config_dir=str(tmp_path))
        script = ConfigCheckScript(config_loader=loader)
        result = script.execute()
        assert result.success is False
        ultra_high = [i for i in result.issues if i.severity == Severity.ULTRA_HIGH]
        assert len(ultra_high) > 0

    def test_script_name(self):
        assert ConfigCheckScript().script_name() == "config_check"
