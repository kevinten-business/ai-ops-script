"""Utility scripts for time processing and configuration management."""

from datetime import datetime, timedelta
from typing import Any, Dict, Optional

from src.base import Script
from src.config import ConfigLoader
from src.models import Issue, ScriptResult, Severity


class TimeUtilScript(Script):
    """Time window calculation and formatting utilities."""

    def script_name(self) -> str:
        return "time_util"

    def execute(self, params: Optional[Dict[str, Any]] = None) -> ScriptResult:
        params = params or {}
        action = params.get("action", "current_time")

        if action == "current_time":
            result_data = self.get_current_time()
        elif action == "time_range":
            result_data = self.calculate_time_range(params.get("range", "1day"))
        elif action == "format":
            result_data = self.format_timestamp(
                params.get("timestamp", datetime.now().isoformat()),
                params.get("format", "%Y-%m-%d %H:%M:%S"),
            )
        else:
            return ScriptResult(
                script_name=self.script_name(),
                success=False,
                summary=f"Unknown action: {action}",
            )

        return ScriptResult(
            script_name=self.script_name(),
            success=True,
            summary=str(result_data),
            metadata={"result": result_data},
        )

    @staticmethod
    def get_current_time() -> Dict[str, str]:
        now = datetime.now()
        return {
            "iso": now.isoformat(),
            "formatted": now.strftime("%Y-%m-%d %H:%M:%S"),
            "timestamp": str(int(now.timestamp())),
        }

    @staticmethod
    def calculate_time_range(range_str: str) -> Dict[str, str]:
        """Calculate start/end times from a range string like '1day', '3days', '1hour'."""
        now = datetime.now()
        amount = int("".join(c for c in range_str if c.isdigit()) or "1")
        unit = "".join(c for c in range_str if c.isalpha()).rstrip("s")

        delta_map = {"day": timedelta(days=amount), "hour": timedelta(hours=amount), "minute": timedelta(minutes=amount)}
        delta = delta_map.get(unit, timedelta(days=1))
        start = now - delta

        return {
            "start": start.isoformat(),
            "end": now.isoformat(),
            "range": range_str,
        }

    @staticmethod
    def format_timestamp(timestamp: str, fmt: str) -> str:
        dt = datetime.fromisoformat(timestamp)
        return dt.strftime(fmt)


class ConfigCheckScript(Script):
    """Validate and report on configuration status."""

    def __init__(self, config_loader: Optional[ConfigLoader] = None):
        super().__init__()
        self.config_loader = config_loader

    def script_name(self) -> str:
        return "config_check"

    def execute(self, params: Optional[Dict[str, Any]] = None) -> ScriptResult:
        issues = []

        if not self.config_loader:
            return ScriptResult(
                script_name=self.script_name(),
                success=False,
                summary="No config loader provided",
            )

        # Check teams config
        try:
            teams = self.config_loader.load_teams()
            if not teams:
                issues.append(Issue(
                    title="No teams configured",
                    description="teams.json contains no team entries",
                    severity=Severity.HIGH,
                ))
            for team in teams:
                if not team.team_group:
                    issues.append(Issue(
                        title=f"Team {team.team_name} missing group",
                        description="teamGroup is required for notification routing",
                        severity=Severity.NORMAL,
                    ))
        except Exception as e:
            issues.append(Issue(
                title="Failed to load teams config",
                description=str(e),
                severity=Severity.ULTRA_HIGH,
            ))

        # Check settings
        try:
            settings = self.config_loader.load_settings()
            if not settings.get("llm", {}).get("enabled"):
                issues.append(Issue(
                    title="LLM analysis disabled",
                    description="AI analysis features will not be available",
                    severity=Severity.NORMAL,
                ))
        except Exception as e:
            issues.append(Issue(
                title="Failed to load settings",
                description=str(e),
                severity=Severity.ULTRA_HIGH,
            ))

        return ScriptResult(
            script_name=self.script_name(),
            success=not any(i.severity == Severity.ULTRA_HIGH for i in issues),
            issues=issues,
            summary=f"Config check: {len(issues)} issues found",
        )
