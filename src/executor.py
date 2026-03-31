"""Parallel execution engine using ThreadPoolExecutor."""

import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Any, Callable, Dict, List, Optional, TypeVar

T = TypeVar("T")

logger = logging.getLogger(__name__)


class TaskResult:
    """Result of a single parallel task execution."""

    def __init__(self, task_id: str, success: bool, data: Any = None, error: Optional[str] = None):
        self.task_id = task_id
        self.success = success
        self.data = data
        self.error = error


class ParallelExecutor:
    """Execute tasks in parallel with error isolation.

    Each task runs independently; one failure doesn't affect others.
    """

    def __init__(self, max_workers: int = 4, timeout_seconds: int = 300):
        self.max_workers = max_workers
        self.timeout_seconds = timeout_seconds

    def execute(
        self,
        tasks: List[Dict[str, Any]],
        task_fn: Callable[[Dict[str, Any]], Any],
    ) -> List[TaskResult]:
        """Execute tasks in parallel, returning results for each.

        Args:
            tasks: List of task dicts, each must have an 'id' key.
            task_fn: Function to call for each task dict.

        Returns:
            List of TaskResult objects, one per task.
        """
        results: List[TaskResult] = []

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_task = {
                executor.submit(task_fn, task): task
                for task in tasks
            }

            for future in as_completed(future_to_task, timeout=self.timeout_seconds):
                task = future_to_task[future]
                task_id = task.get("id", "unknown")
                try:
                    data = future.result()
                    results.append(TaskResult(task_id=task_id, success=True, data=data))
                except Exception as e:
                    logger.error("Task %s failed: %s", task_id, e)
                    results.append(TaskResult(task_id=task_id, success=False, error=str(e)))

        return results
