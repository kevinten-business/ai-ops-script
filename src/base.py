"""Abstract base class for all operation scripts."""

import logging
import time
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

from src.models import ScriptResult


class Script(ABC):
    """Base class for all operation scripts.

    Uses Template Method pattern: run() orchestrates lifecycle,
    subclasses implement execute() and script_name().
    """

    def __init__(self):
        self.logger = logging.getLogger(self.script_name())
        self._start_time: Optional[float] = None

    @abstractmethod
    def execute(self, params: Optional[Dict[str, Any]] = None) -> ScriptResult:
        """Execute the script logic. Subclasses must implement this."""
        pass

    @abstractmethod
    def script_name(self) -> str:
        """Return the script's unique name."""
        pass

    def before_execute(self, params: Optional[Dict[str, Any]] = None) -> None:
        """Hook called before execute(). Override for setup logic."""
        pass

    def after_execute(self, result: ScriptResult) -> None:
        """Hook called after execute(). Override for cleanup logic."""
        pass

    def run(self, params: Optional[Dict[str, Any]] = None) -> ScriptResult:
        """Run the full script lifecycle: before -> execute -> after."""
        self._start_time = time.time()
        self.logger.info("Starting script: %s", self.script_name())

        try:
            self.before_execute(params)
            result = self.execute(params)
            self.after_execute(result)

            elapsed = time.time() - self._start_time
            self.logger.info(
                "Script %s completed in %.2fs (success=%s)",
                self.script_name(), elapsed, result.success,
            )
            result.metadata["elapsed_seconds"] = round(elapsed, 2)
            return result

        except Exception as e:
            elapsed = time.time() - self._start_time
            self.logger.error(
                "Script %s failed after %.2fs: %s",
                self.script_name(), elapsed, e,
            )
            return ScriptResult(
                script_name=self.script_name(),
                success=False,
                summary=f"Script failed: {e}",
                metadata={"elapsed_seconds": round(elapsed, 2), "error": str(e)},
            )
