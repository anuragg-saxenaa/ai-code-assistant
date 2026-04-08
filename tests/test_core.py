"""Tests for ai_code_assistant."""
import pytest
from ai_code_assistant.core import load_config, get_project_structure


def test_load_config_defaults():
    """Test that load_config returns defaults when no config files exist."""
    config = load_config("/nonexistent")
    assert "model" in config
    assert "context" in config


def test_project_structure_handles_missing_dir(tmp_path):
    """Test get_project_structure doesn't crash on missing directory."""
    # Should not raise
    result = get_project_structure("/nonexistent", ["*.py"], [])
    assert result == ""
