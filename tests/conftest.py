import json
import os
import tempfile

import pytest


@pytest.fixture
def tmp_config_dir(tmp_path):
    """Create a temporary config directory with sample configs."""
    config_dir = tmp_path / "config"
    config_dir.mkdir()

    teams = {
        "teams": [
            {
                "teamName": "TeamAlpha",
                "teamConfig": "team_alpha_apps.json",
                "teamGroup": "group_alpha",
                "teamHighBot": "bot_token_alpha",
                "teamParentId": "parent_alpha"
            },
            {
                "teamName": "TeamBeta",
                "teamConfig": "team_beta_apps.json",
                "teamGroup": "group_beta",
                "teamHighBot": "bot_token_beta",
                "teamParentId": "parent_beta"
            }
        ]
    }

    settings = {
        "llm": {
            "enabled": True,
            "model": "gpt-4",
            "max_tokens": 2000,
            "temperature": 0.3
        },
        "executor": {
            "max_workers": 4,
            "timeout_seconds": 300
        },
        "notification": {
            "enabled": True,
            "default_channel": "ops-alerts"
        },
        "logging": {
            "level": "INFO",
            "format": "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
        }
    }

    (config_dir / "teams.json").write_text(json.dumps(teams, indent=2))
    (config_dir / "settings.json").write_text(json.dumps(settings, indent=2))

    return config_dir
