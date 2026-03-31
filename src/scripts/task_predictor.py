"""Task execution prediction and trend analysis script."""

from typing import Any, Dict, List, Optional

from src.base import Script
from src.models import Issue, ScriptResult, Severity


class TaskPredictorScript(Script):
    """Predict task execution trends and identify potential issues."""

    def __init__(self):
        super().__init__()

    def script_name(self) -> str:
        return "task_predictor"

    def execute(self, params: Optional[Dict[str, Any]] = None) -> ScriptResult:
        params = params or {}

        # 1. Collect historical task data
        history = self.collect_task_history()

        # 2. Analyze execution trends
        trends = self.analyze_execution_trends(history)

        # 3. Generate predictions
        predictions = self.generate_predictions(trends)

        # 4. Identify risks
        issues = self.identify_risks(predictions)

        return ScriptResult(
            script_name=self.script_name(),
            success=True,
            issues=issues,
            summary=f"Analyzed {len(history)} historical tasks, {len(predictions)} predictions generated",
            metadata={"trends": trends, "predictions": predictions},
        )

    def collect_task_history(self) -> List[Dict[str, Any]]:
        """Collect historical task execution data."""
        return [
            {"task": "daily_backup", "avg_duration_min": 45, "success_rate": 0.98, "trend": "stable"},
            {"task": "data_sync", "avg_duration_min": 120, "success_rate": 0.85, "trend": "degrading"},
            {"task": "health_check", "avg_duration_min": 5, "success_rate": 0.99, "trend": "stable"},
            {"task": "log_rotation", "avg_duration_min": 15, "success_rate": 0.70, "trend": "degrading"},
        ]

    def analyze_execution_trends(self, history: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Analyze trends in task execution patterns."""
        trends = []
        for task in history:
            trend_info = {
                "task": task["task"],
                "avg_duration_min": task["avg_duration_min"],
                "success_rate": task["success_rate"],
                "trend": task["trend"],
                "at_risk": task["success_rate"] < 0.90 or task["trend"] == "degrading",
            }
            trends.append(trend_info)
        return trends

    def generate_predictions(self, trends: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate predictions for future task execution."""
        predictions = []
        for trend in trends:
            predicted_success = trend["success_rate"]
            if trend["trend"] == "degrading":
                predicted_success = max(0, predicted_success - 0.10)

            predictions.append({
                "task": trend["task"],
                "predicted_success_rate": round(predicted_success, 2),
                "predicted_duration_min": trend["avg_duration_min"],
                "risk_level": "high" if predicted_success < 0.80 else "normal",
            })
        return predictions

    def identify_risks(self, predictions: List[Dict[str, Any]]) -> List[Issue]:
        """Identify high-risk tasks from predictions."""
        issues = []
        for pred in predictions:
            if pred["risk_level"] == "high":
                issues.append(Issue(
                    title=f"Task at risk: {pred['task']}",
                    description=f"Predicted success rate: {pred['predicted_success_rate']:.0%}",
                    severity=Severity.HIGH,
                    source="task_predictor",
                    metadata={"predicted_success_rate": pred["predicted_success_rate"]},
                ))
        return issues
