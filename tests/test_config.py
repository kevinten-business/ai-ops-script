"""Tests for configuration system."""

import os

import pytest

from src.config import ConfigLoader


class TestConfigLoader:
    def test_load_teams(self, tmp_config_dir):
        loader = ConfigLoader(config_dir=str(tmp_config_dir))
        teams = loader.load_teams()
        assert len(teams) == 2
        assert teams[0].team_name == "TeamAlpha"
        assert teams[1].team_name == "TeamBeta"

    def test_load_settings(self, tmp_config_dir):
        loader = ConfigLoader(config_dir=str(tmp_config_dir))
        settings = loader.load_settings()
        assert settings["llm"]["enabled"] is True
        assert settings["executor"]["max_workers"] == 4

    def test_env_override(self, tmp_config_dir, monkeypatch):
        monkeypatch.setenv("AIOPS_LLM__ENABLED", "false")
        monkeypatch.setenv("AIOPS_EXECUTOR__MAX_WORKERS", "8")
        loader = ConfigLoader(config_dir=str(tmp_config_dir))
        settings = loader.load_settings()
        assert settings["llm"]["enabled"] is False
        assert settings["executor"]["max_workers"] == 8

    def test_missing_file_raises(self, tmp_path):
        loader = ConfigLoader(config_dir=str(tmp_path))
        with pytest.raises(FileNotFoundError):
            loader.load_teams()

    def test_parse_value_types(self):
        assert ConfigLoader._parse_value("true") is True
        assert ConfigLoader._parse_value("false") is False
        assert ConfigLoader._parse_value("42") == 42
        assert ConfigLoader._parse_value("3.14") == 3.14
        assert ConfigLoader._parse_value("hello") == "hello"
