"""Log scanning script with threshold-based alerting."""

from typing import Any, Dict, List, Optional

from src.base import Script
from src.models import Issue, ScriptResult, Severity


class LogScannerScript(Script):
    """Scan logs for error patterns and threshold violations."""

    DEFAULT_THRESHOLDS = {
        "error_rate_pct": 5.0,
        "warn_rate_pct": 20.0,
        "latency_p99_ms": 1000,
    }

    def __init__(self, thresholds: Optional[Dict[str, float]] = None):
        super().__init__()
        self.thresholds = thresholds or self.DEFAULT_THRESHOLDS.copy()

    def script_name(self) -> str:
        return "log_scanner"

    def execute(self, params: Optional[Dict[str, Any]] = None) -> ScriptResult:
        params = params or {}
        patterns = params.get("patterns", ["ERROR", "WARN", "FATAL"])
        source = params.get("source", "application")

        # 1. Scan logs
        scan_results = self.scan_logs(source, patterns)

        # 2. Check thresholds
        issues = self.check_thresholds(scan_results)

        return ScriptResult(
            script_name=self.script_name(),
            success=True,
            issues=issues,
            summary=f"Scanned {source}: {len(scan_results)} patterns matched, {len(issues)} threshold violations",
            metadata={"scan_results": scan_results},
        )

    def scan_logs(self, source: str, patterns: List[str]) -> List[Dict[str, Any]]:
        """Scan log source for matching patterns."""
        # In production, this reads actual log files or queries log aggregation systems.
        return [
            {"pattern": "ERROR", "count": 120, "total_lines": 10000, "rate_pct": 1.2},
            {"pattern": "WARN", "count": 2500, "total_lines": 10000, "rate_pct": 25.0},
            {"pattern": "FATAL", "count": 3, "total_lines": 10000, "rate_pct": 0.03},
        ]

    def check_thresholds(self, scan_results: List[Dict[str, Any]]) -> List[Issue]:
        """Check scan results against configured thresholds."""
        issues = []

        for result in scan_results:
            pattern = result["pattern"]
            rate = result.get("rate_pct", 0)
            count = result.get("count", 0)

            if pattern == "FATAL" and count > 0:
                issues.append(Issue(
                    title=f"FATAL logs detected: {count} occurrences",
                    description=f"Fatal error rate: {rate:.2f}%",
                    severity=Severity.ULTRA_HIGH,
                    source="log_scanner",
                    count=count,
                ))
            elif pattern == "ERROR" and rate > self.thresholds.get("error_rate_pct", 5.0):
                issues.append(Issue(
                    title=f"Error rate threshold exceeded: {rate:.1f}%",
                    description=f"Threshold: {self.thresholds['error_rate_pct']}%, actual: {rate:.1f}%",
                    severity=Severity.HIGH,
                    source="log_scanner",
                    count=count,
                ))
            elif pattern == "WARN" and rate > self.thresholds.get("warn_rate_pct", 20.0):
                issues.append(Issue(
                    title=f"Warning rate threshold exceeded: {rate:.1f}%",
                    description=f"Threshold: {self.thresholds['warn_rate_pct']}%, actual: {rate:.1f}%",
                    severity=Severity.NORMAL,
                    source="log_scanner",
                    count=count,
                ))

        return issues
