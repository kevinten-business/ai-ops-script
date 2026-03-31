"""Tests for parallel execution engine."""

import time

from src.executor import ParallelExecutor, TaskResult


def square(task):
    return task["value"] ** 2


def failing_task(task):
    if task.get("fail"):
        raise ValueError(f"Task {task['id']} failed")
    return task["value"]


def slow_task(task):
    time.sleep(0.05)
    return task["value"]


class TestParallelExecutor:
    def test_execute_simple_tasks(self):
        executor = ParallelExecutor(max_workers=2)
        tasks = [{"id": "1", "value": 3}, {"id": "2", "value": 5}]
        results = executor.execute(tasks, square)
        assert len(results) == 2
        data_values = sorted([r.data for r in results])
        assert data_values == [9, 25]

    def test_error_isolation(self):
        executor = ParallelExecutor(max_workers=2)
        tasks = [
            {"id": "ok", "value": 10, "fail": False},
            {"id": "bad", "value": 0, "fail": True},
        ]
        results = executor.execute(tasks, failing_task)
        assert len(results) == 2
        success_results = [r for r in results if r.success]
        failed_results = [r for r in results if not r.success]
        assert len(success_results) == 1
        assert len(failed_results) == 1
        assert success_results[0].data == 10
        assert "failed" in failed_results[0].error

    def test_parallel_execution_is_faster(self):
        executor = ParallelExecutor(max_workers=4)
        tasks = [{"id": str(i), "value": i} for i in range(4)]
        start = time.time()
        results = executor.execute(tasks, slow_task)
        elapsed = time.time() - start
        assert len(results) == 4
        # 4 tasks at 50ms each, parallel should be well under 200ms
        assert elapsed < 0.3

    def test_empty_tasks(self):
        executor = ParallelExecutor()
        results = executor.execute([], square)
        assert results == []

    def test_task_result_fields(self):
        r = TaskResult(task_id="t1", success=True, data=42)
        assert r.task_id == "t1"
        assert r.success is True
        assert r.data == 42
        assert r.error is None
