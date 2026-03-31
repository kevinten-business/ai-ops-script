"""Tests for Script base class."""

from typing import Any, Dict, Optional

import pytest

from src.base import Script
from src.models import ScriptResult


class DummyScript(Script):
    """Concrete script for testing."""

    def script_name(self) -> str:
        return "dummy_script"

    def execute(self, params: Optional[Dict[str, Any]] = None) -> ScriptResult:
        return ScriptResult(
            script_name=self.script_name(),
            success=True,
            summary="Dummy executed",
        )


class FailingScript(Script):
    """Script that raises an exception."""

    def script_name(self) -> str:
        return "failing_script"

    def execute(self, params: Optional[Dict[str, Any]] = None) -> ScriptResult:
        raise RuntimeError("Something went wrong")


class HookTrackingScript(Script):
    """Script that tracks lifecycle hook calls."""

    def __init__(self):
        super().__init__()
        self.hooks_called = []

    def script_name(self) -> str:
        return "hook_tracking"

    def before_execute(self, params=None):
        self.hooks_called.append("before")

    def execute(self, params=None):
        self.hooks_called.append("execute")
        return ScriptResult(script_name=self.script_name(), success=True)

    def after_execute(self, result):
        self.hooks_called.append("after")


class TestScript:
    def test_cannot_instantiate_abc(self):
        with pytest.raises(TypeError):
            Script()

    def test_run_returns_result(self):
        script = DummyScript()
        result = script.run()
        assert result.success is True
        assert result.script_name == "dummy_script"
        assert "elapsed_seconds" in result.metadata

    def test_run_catches_exception(self):
        script = FailingScript()
        result = script.run()
        assert result.success is False
        assert "Something went wrong" in result.summary
        assert "error" in result.metadata

    def test_lifecycle_hooks_order(self):
        script = HookTrackingScript()
        script.run()
        assert script.hooks_called == ["before", "execute", "after"]

    def test_execute_with_params(self):
        script = DummyScript()
        result = script.run({"key": "value"})
        assert result.success is True

    def test_script_name(self):
        script = DummyScript()
        assert script.script_name() == "dummy_script"
