"""Configuration loader for teams and settings."""

import json
import os
from typing import Any, Dict, List, Optional

from src.models import TeamConfig


class ConfigLoader:
    """Loads and merges configuration from JSON files and environment variables."""

    def __init__(self, config_dir: str = "config"):
        self.config_dir = config_dir

    def _load_json(self, filename: str) -> Dict[str, Any]:
        path = os.path.join(self.config_dir, filename)
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    def load_teams(self) -> List[TeamConfig]:
        """Load team configurations from teams.json."""
        data = self._load_json("teams.json")
        return [TeamConfig.from_dict(t) for t in data.get("teams", [])]

    def load_settings(self) -> Dict[str, Any]:
        """Load settings from settings.json with env var overrides.

        Environment variables override nested keys using double-underscore notation:
        AIOPS_LLM__ENABLED=false overrides settings["llm"]["enabled"].
        """
        settings = self._load_json("settings.json")
        self._apply_env_overrides(settings)
        return settings

    def _apply_env_overrides(self, settings: Dict[str, Any]) -> None:
        """Apply AIOPS_ prefixed environment variables as overrides."""
        prefix = "AIOPS_"
        for key, value in os.environ.items():
            if not key.startswith(prefix):
                continue
            parts = key[len(prefix):].lower().split("__")
            self._set_nested(settings, parts, self._parse_value(value))

    @staticmethod
    def _set_nested(d: Dict[str, Any], keys: List[str], value: Any) -> None:
        for key in keys[:-1]:
            d = d.setdefault(key, {})
        d[keys[-1]] = value

    @staticmethod
    def _parse_value(value: str) -> Any:
        """Parse string values to appropriate Python types."""
        if value.lower() in ("true", "false"):
            return value.lower() == "true"
        try:
            return int(value)
        except ValueError:
            pass
        try:
            return float(value)
        except ValueError:
            pass
        return value
