"""Tests for report generator."""

from src.models import AnalysisResult, Issue, ScriptResult, Severity
from src.report import ReportGenerator


class TestReportGenerator:
    def test_generate_empty_report(self):
        gen = ReportGenerator()
        report = gen.generate([], title="Empty Report")
        assert "# Empty Report" in report
        assert "Scripts Executed:** 0" in report

    def test_generate_with_results(self):
        gen = ReportGenerator()
        results = [
            ScriptResult(
                script_name="error_analysis",
                success=True,
                issues=[
                    Issue(title="High Error Rate", description="5% errors", severity=Severity.HIGH, count=42),
                    Issue(title="Timeout", description="Slow response", severity=Severity.NORMAL),
                ],
                summary="Found 2 issues",
            ),
        ]
        report = gen.generate(results)
        assert "error_analysis" in report
        assert "High Error Rate" in report
        assert "Timeout" in report
        assert "✅ Pass" in report

    def test_failed_script_shows_fail(self):
        gen = ReportGenerator()
        results = [
            ScriptResult(script_name="broken", success=False, summary="Crashed"),
        ]
        report = gen.generate(results)
        assert "❌ Fail" in report

    def test_analysis_section_included(self):
        gen = ReportGenerator()
        results = [
            ScriptResult(
                script_name="test",
                success=True,
                analysis=AnalysisResult(
                    root_cause="Memory leak",
                    impact_assessment="30% requests affected",
                    recommendations=["Increase memory", "Add eviction"],
                    confidence_score=0.85,
                ),
            ),
        ]
        report = gen.generate(results)
        assert "Memory leak" in report
        assert "85%" in report
        assert "Increase memory" in report

    def test_severity_emojis(self):
        gen = ReportGenerator()
        results = [
            ScriptResult(
                script_name="test",
                success=True,
                issues=[
                    Issue(title="Crit", description="d", severity=Severity.ULTRA_HIGH),
                    Issue(title="Warn", description="d", severity=Severity.HIGH),
                    Issue(title="Info", description="d", severity=Severity.NORMAL),
                ],
            ),
        ]
        report = gen.generate(results)
        assert "🔴" in report
        assert "🟡" in report
        assert "🟢" in report
