"""CLI entry point for the AI Ops Script system."""

import argparse
import json
import logging
import sys
from typing import Any, Callable, Dict

from src.base import Script
from src.config import ConfigLoader
from src.llm_client import MockLLMClient
from src.notification import NotificationRouter
from src.report import ReportGenerator
from src.scripts.alert_analysis import BigEyesTeamAnalyser
from src.scripts.error_analysis import AppErrorDayScript, AppErrorMgTeamScript
from src.scripts.log_scanner import LogScannerScript
from src.scripts.log_tracer import LogTracerScript
from src.scripts.task_predictor import TaskPredictorScript
from src.scripts.utils_script import ConfigCheckScript, TimeUtilScript


def build_registry(config_dir: str = "config") -> Dict[str, Callable[[], Script]]:
    """Build the script registry mapping names to factory functions."""
    config_loader = ConfigLoader(config_dir=config_dir)
    llm_client = MockLLMClient()
    router = NotificationRouter()

    return {
        "error_day": lambda: AppErrorDayScript(llm_client=llm_client, notification_router=router),
        "error_mg_team": lambda: AppErrorMgTeamScript(
            config_loader=config_loader, llm_client=llm_client, notification_router=router,
        ),
        "alert_analysis": lambda: BigEyesTeamAnalyser(llm_client=llm_client),
        "log_scanner": lambda: LogScannerScript(),
        "log_tracer": lambda: LogTracerScript(llm_client=llm_client),
        "task_predictor": lambda: TaskPredictorScript(),
        "time_util": lambda: TimeUtilScript(),
        "config_check": lambda: ConfigCheckScript(config_loader=config_loader),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="AI Ops Script - Intelligent Operations Scripting Framework",
    )
    subparsers = parser.add_subparsers(dest="command")

    # list command
    subparsers.add_parser("list", help="List all available scripts")

    # run command
    run_parser = subparsers.add_parser("run", help="Run a script")
    run_parser.add_argument("script", help="Script name to run")
    run_parser.add_argument("--params", type=str, default="{}", help="JSON parameters")
    run_parser.add_argument("--config-dir", default="config", help="Config directory path")
    run_parser.add_argument("--report", action="store_true", help="Generate Markdown report")
    run_parser.add_argument("-v", "--verbose", action="store_true", help="Verbose logging")

    args = parser.parse_args(argv)

    if args.command is None:
        parser.print_help()
        return 0

    # Setup logging
    level = logging.DEBUG if getattr(args, "verbose", False) else logging.INFO
    logging.basicConfig(level=level, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")

    config_dir = getattr(args, "config_dir", "config")
    registry = build_registry(config_dir)

    if args.command == "list":
        print("Available scripts:")
        for name in sorted(registry.keys()):
            script = registry[name]()
            print(f"  - {name} ({script.script_name()})")
        return 0

    if args.command == "run":
        if args.script not in registry:
            print(f"Error: Unknown script '{args.script}'. Use 'list' to see available scripts.")
            return 1

        params = json.loads(args.params)
        script = registry[args.script]()
        result = script.run(params)

        if args.report:
            report = ReportGenerator().generate([result])
            print(report)
        else:
            print(f"Script: {result.script_name}")
            print(f"Status: {'SUCCESS' if result.success else 'FAILED'}")
            print(f"Summary: {result.summary}")
            if result.issues:
                print(f"Issues: {len(result.issues)}")
                for issue in result.issues:
                    print(f"  [{issue.severity.value}] {issue.title}")
            if result.analysis:
                print(f"Root Cause: {result.analysis.root_cause}")
                print(f"Confidence: {result.analysis.confidence_score:.0%}")

        return 0 if result.success else 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
