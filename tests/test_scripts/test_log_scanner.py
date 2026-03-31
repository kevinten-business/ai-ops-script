"""Tests for log scanner script."""

from src.models import Severity
from src.scripts.log_scanner import LogScannerScript


class TestLogScannerScript:
    def test_execute_returns_result(self):
        script = LogScannerScript()
        result = script.execute()
        assert result.success is True

    def test_detects_fatal_issues(self):
        script = LogScannerScript()
        result = script.execute()
        fatal_issues = [i for i in result.issues if "FATAL" in i.title]
        assert len(fatal_issues) == 1
        assert fatal_issues[0].severity == Severity.ULTRA_HIGH

    def test_detects_warn_threshold(self):
        script = LogScannerScript()
        result = script.execute()
        warn_issues = [i for i in result.issues if "Warning rate" in i.title]
        assert len(warn_issues) == 1
        assert warn_issues[0].severity == Severity.NORMAL

    def test_custom_thresholds(self):
        # With error threshold at 0.5%, the 1.2% error rate should trigger
        script = LogScannerScript(thresholds={"error_rate_pct": 0.5, "warn_rate_pct": 20.0})
        result = script.execute()
        error_issues = [i for i in result.issues if "Error rate" in i.title]
        assert len(error_issues) == 1

    def test_scan_results_in_metadata(self):
        script = LogScannerScript()
        result = script.execute()
        assert "scan_results" in result.metadata

    def test_script_name(self):
        assert LogScannerScript().script_name() == "log_scanner"
