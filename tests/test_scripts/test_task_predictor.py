"""Tests for task predictor script."""

from src.models import Severity
from src.scripts.task_predictor import TaskPredictorScript


class TestTaskPredictorScript:
    def test_execute_returns_result(self):
        script = TaskPredictorScript()
        result = script.execute()
        assert result.success is True

    def test_identifies_at_risk_tasks(self):
        script = TaskPredictorScript()
        result = script.execute()
        # data_sync (0.85 degrading -> 0.75) and log_rotation (0.70 degrading -> 0.60)
        assert len(result.issues) == 2
        for issue in result.issues:
            assert issue.severity == Severity.HIGH

    def test_predictions_in_metadata(self):
        script = TaskPredictorScript()
        result = script.execute()
        assert "predictions" in result.metadata
        assert len(result.metadata["predictions"]) == 4

    def test_degrading_trend_reduces_predicted_rate(self):
        script = TaskPredictorScript()
        result = script.execute()
        predictions = result.metadata["predictions"]
        data_sync = next(p for p in predictions if p["task"] == "data_sync")
        # 0.85 - 0.10 = 0.75
        assert data_sync["predicted_success_rate"] == 0.75

    def test_stable_trend_unchanged(self):
        script = TaskPredictorScript()
        result = script.execute()
        predictions = result.metadata["predictions"]
        backup = next(p for p in predictions if p["task"] == "daily_backup")
        assert backup["predicted_success_rate"] == 0.98

    def test_script_name(self):
        assert TaskPredictorScript().script_name() == "task_predictor"
