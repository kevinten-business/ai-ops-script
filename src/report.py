"""Markdown report generator for script results."""

from datetime import datetime
from typing import List

from src.models import AnalysisResult, Issue, ScriptResult, Severity


class ReportGenerator:
    """Generates Markdown reports from script execution results."""

    SEVERITY_EMOJI = {
        Severity.ULTRA_HIGH: "🔴",
        Severity.HIGH: "🟡",
        Severity.NORMAL: "🟢",
    }

    def generate(self, results: List[ScriptResult], title: str = "Operations Report") -> str:
        """Generate a full Markdown report from multiple script results."""
        lines = [
            f"# {title}",
            "",
            f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"**Scripts Executed:** {len(results)}",
            "",
            "---",
            "",
        ]

        # Summary table
        lines.extend(self._generate_summary_table(results))
        lines.append("")

        # Details per script
        for result in results:
            lines.extend(self._generate_script_section(result))
            lines.append("")

        return "\n".join(lines)

    def _generate_summary_table(self, results: List[ScriptResult]) -> List[str]:
        lines = [
            "## Summary",
            "",
            "| Script | Status | Issues | High+ Issues |",
            "|--------|--------|--------|-------------|",
        ]
        for r in results:
            status = "✅ Pass" if r.success else "❌ Fail"
            total = len(r.issues)
            high_plus = sum(
                1 for i in r.issues
                if i.severity in (Severity.HIGH, Severity.ULTRA_HIGH)
            )
            lines.append(f"| {r.script_name} | {status} | {total} | {high_plus} |")
        return lines

    def _generate_script_section(self, result: ScriptResult) -> List[str]:
        lines = [
            f"## {result.script_name}",
            "",
            f"**Status:** {'Success' if result.success else 'Failed'}",
        ]
        if result.summary:
            lines.append(f"**Summary:** {result.summary}")
        lines.append("")

        if result.issues:
            lines.extend(self._generate_issues_section(result.issues))
            lines.append("")

        if result.analysis:
            lines.extend(self._generate_analysis_section(result.analysis))

        return lines

    def _generate_issues_section(self, issues: List[Issue]) -> List[str]:
        lines = ["### Issues", ""]
        for i, issue in enumerate(issues, 1):
            emoji = self.SEVERITY_EMOJI.get(issue.severity, "⚪")
            lines.append(f"{i}. {emoji} **{issue.title}** [{issue.severity.value}]")
            lines.append(f"   - {issue.description}")
            if issue.source:
                lines.append(f"   - Source: `{issue.source}`")
            if issue.count > 1:
                lines.append(f"   - Occurrences: {issue.count}")
        return lines

    def _generate_analysis_section(self, analysis: AnalysisResult) -> List[str]:
        lines = [
            "### AI Analysis",
            "",
            f"**Root Cause:** {analysis.root_cause}",
            "",
            f"**Impact:** {analysis.impact_assessment}",
            "",
            f"**Confidence:** {analysis.confidence_score:.0%}",
            "",
            "**Recommendations:**",
        ]
        for rec in analysis.recommendations:
            lines.append(f"- {rec}")
        return lines
