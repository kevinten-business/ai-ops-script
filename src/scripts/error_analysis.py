"""Multi-team application error analysis scripts."""

from typing import Any, Dict, List, Optional

from src.base import Script
from src.config import ConfigLoader
from src.executor import ParallelExecutor
from src.llm_client import LLMClient, MockLLMClient
from src.models import AnalysisResult, Issue, ScriptResult, Severity, TeamConfig
from src.notification import NotificationRouter
from src.report import ReportGenerator


class AppErrorDayScript(Script):
    """Single-team daily error analysis script."""

    def __init__(
        self,
        llm_client: Optional[LLMClient] = None,
        notification_router: Optional[NotificationRouter] = None,
    ):
        super().__init__()
        self.llm_client = llm_client or MockLLMClient()
        self.notification_router = notification_router or NotificationRouter()

    def script_name(self) -> str:
        return "app_error_day"

    def execute(self, params: Optional[Dict[str, Any]] = None) -> ScriptResult:
        params = params or {}
        time_range = params.get("time_range", "1day")
        enable_llm = params.get("enable_llm", True)

        # 1. Collect error data
        error_data = self.collect_error_data(time_range)

        # 2. Detect issues
        issues = self.detect_issues(error_data)

        # 3. LLM analysis for high-severity issues
        analysis = None
        if enable_llm and any(i.severity != Severity.NORMAL for i in issues):
            analysis = self.perform_llm_analysis(issues)

        return ScriptResult(
            script_name=self.script_name(),
            success=True,
            issues=issues,
            analysis=analysis,
            summary=f"Found {len(issues)} issues in {time_range} window",
        )

    def collect_error_data(self, time_range: str) -> List[Dict[str, Any]]:
        """Collect error data from monitoring sources (CAT, logs, etc.)."""
        # In production, this would query actual data sources.
        # Returns sample data structure for framework demonstration.
        return [
            {"app_id": "app-001", "error_type": "NullPointerException", "count": 150, "service": "user-service"},
            {"app_id": "app-002", "error_type": "TimeoutException", "count": 45, "service": "order-service"},
            {"app_id": "app-003", "error_type": "ConnectionRefused", "count": 8, "service": "payment-service"},
        ]

    def detect_issues(self, error_data: List[Dict[str, Any]]) -> List[Issue]:
        """Classify error data into issues with severity levels."""
        issues = []
        for entry in error_data:
            count = entry.get("count", 0)
            if count >= 100:
                severity = Severity.ULTRA_HIGH
            elif count >= 30:
                severity = Severity.HIGH
            else:
                severity = Severity.NORMAL

            issues.append(Issue(
                title=f"{entry['error_type']} in {entry.get('service', 'unknown')}",
                description=f"Error count: {count} in recent window",
                severity=severity,
                source=entry.get("service", ""),
                app_id=entry.get("app_id", ""),
                count=count,
            ))
        return issues

    def perform_llm_analysis(self, issues: List[Issue]) -> AnalysisResult:
        """Use LLM to perform root cause analysis on high-severity issues."""
        high_issues = [i for i in issues if i.severity != Severity.NORMAL]
        error_data = {
            "issue_count": len(high_issues),
            "issues": "; ".join(f"{i.title} (count={i.count})" for i in high_issues),
        }
        prompt = self.llm_client.build_prompt(error_data)
        return self.llm_client.analyze(prompt)


class AppErrorMgTeamScript(AppErrorDayScript):
    """Multi-team application error analysis with parallel execution."""

    def __init__(
        self,
        config_loader: Optional[ConfigLoader] = None,
        llm_client: Optional[LLMClient] = None,
        notification_router: Optional[NotificationRouter] = None,
        max_workers: int = 4,
    ):
        super().__init__(llm_client=llm_client, notification_router=notification_router)
        self.config_loader = config_loader
        self.executor = ParallelExecutor(max_workers=max_workers)

    def script_name(self) -> str:
        return "app_error_mg_team"

    def execute(self, params: Optional[Dict[str, Any]] = None) -> ScriptResult:
        params = params or {}
        enable_llm = params.get("enable_llm", True)

        # 1. Load team configurations
        team_configs = self.load_team_configs()

        # 2. Parallel execution per team
        tasks = [{"id": tc.team_name, "team_config": tc, "params": params} for tc in team_configs]
        task_results = self.executor.execute(tasks, self._analyze_team)

        # 3. Aggregate results
        all_issues: List[Issue] = []
        for tr in task_results:
            if tr.success and tr.data:
                all_issues.extend(tr.data)

        # 4. LLM analysis on aggregated high-severity issues
        analysis = None
        if enable_llm and any(i.severity != Severity.NORMAL for i in all_issues):
            analysis = self.perform_llm_analysis(all_issues)

        # 5. Send notifications
        for tc in team_configs:
            team_issues = [i for i in all_issues if i.metadata.get("team") == tc.team_name]
            if team_issues:
                self.notification_router.route_batch(team_issues, tc)

        return ScriptResult(
            script_name=self.script_name(),
            success=True,
            issues=all_issues,
            analysis=analysis,
            summary=f"Analyzed {len(team_configs)} teams, found {len(all_issues)} total issues",
        )

    def load_team_configs(self) -> List[TeamConfig]:
        """Load team configs from config loader or return defaults."""
        if self.config_loader:
            return self.config_loader.load_teams()
        return []

    def _analyze_team(self, task: Dict[str, Any]) -> List[Issue]:
        """Analyze a single team's errors (runs in parallel)."""
        team_config: TeamConfig = task["team_config"]
        self.logger.info("Analyzing team: %s", team_config.team_name)

        error_data = self.collect_error_data(task.get("params", {}).get("time_range", "1day"))
        issues = self.detect_issues(error_data)

        # Tag issues with team info
        for issue in issues:
            issue.metadata["team"] = team_config.team_name

        return issues
